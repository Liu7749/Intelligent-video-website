import os
import re
from typing import List

import requests
from flask import Blueprint, request, jsonify, current_app
from sqlalchemy import text

from ..extensions import db
from ..models.models import MovDetail


ai_search_bp = Blueprint('ai_search_bp', __name__)


def _get_schema_for_movdetail() -> str:
    cols = []
    for c in MovDetail.__table__.columns:
        cols.append(f"{c.name} ({c.type})")
    return "table name: sakura_movdetail\n" + "\n".join(cols)


def _terms_from_question(question: str) -> List[str]:
    # extract Chinese/word tokens, keep tokens length>1 to avoid noise
    tokens = re.findall(r"[\u4e00-\u9fff\w]+", question)
    return [t for t in tokens if len(t) > 1]


def generate_sql(question: str, schema: str) -> str:
    """Generate an SQL query for SQLite using a simple heuristic fallback.

    If an LLM integration is configured later, this function can be extended to call it.
    For now we implement robust heuristics that work offline.
    """
    q = question.lower()

    # If Ollama is configured, try using it to generate SQL first
    ollama_url = os.environ.get('OLLAMA_URL')
    ollama_model = os.environ.get('OLLAMA_MODEL', 'gpt-oss:20b')
    if ollama_url:
        prompt = f"""
You are a SQL assistant for SQLite/MySQL. Given the schema and the user's question, produce a single SQL query that answers the question.

Schema:
{schema}

User question:
{question}

Respond ONLY with the SQL query text (no explanation). If you cannot, return an empty string.
"""
        try:
            resp = requests.post(
                f"{ollama_url.rstrip('/')}/chat",
                json={
                    "model": ollama_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 1024,
                },
                timeout=10,
            )
            if resp.ok:
                data = resp.json()
                # Try a few common response shapes
                text_out = None
                if isinstance(data, dict):
                    # Ollama may return { 'choices': [ { 'message': { 'content': 'SQL...' } } ] }
                    choices = data.get('choices') or data.get('results')
                    if choices and len(choices) > 0:
                        c0 = choices[0]
                        if isinstance(c0, dict):
                            msg = c0.get('message') or c0.get('content') or c0.get('output')
                            if isinstance(msg, dict):
                                text_out = msg.get('content')
                            elif isinstance(msg, str):
                                text_out = msg
                    # fallback top-level text
                    if not text_out:
                        text_out = data.get('text') or data.get('output')

                if text_out:
                    # strip code fences
                    text_out = re.sub(r"^```sql\n|```$", "", text_out.strip(), flags=re.I)
                    # return only first statement
                    sql_candidate = text_out.split(';')
                    if sql_candidate:
                        return sql_candidate[0].strip() + (';' if ';' in text_out else '')
        except Exception:
            # On any error, fall back to heuristic
            pass

    # Heuristic: top/most by hits
    if any(k in q for k in ("top", "most", "最多", "最高")) and any(h in q for h in ("hits", "播放", "点击", "views", "热度", "热度")):
        # try to capture a requested N
        m = re.search(r"(top|前)\s*(\d{1,3})", q)
        limit = int(m.group(2)) if m else 10
        return f"SELECT vod_name, vod_hits, vod_remarks, vod_time FROM sakura_movdetail WHERE vod_hits IS NOT NULL ORDER BY vod_hits DESC LIMIT {limit};"

    # Heuristic: actor/director/year filters
    if any(k in q for k in ("演员", "主演", "主演是", "actor")):
        terms = _terms_from_question(question)
        if terms:
            term = terms[-1]
            return f"SELECT * FROM sakura_movdetail WHERE vod_actor LIKE '%{term}%' LIMIT 200;"

    if any(k in q for k in ("导演", "director")):
        terms = _terms_from_question(question)
        if terms:
            term = terms[-1]
            return f"SELECT * FROM sakura_movdetail WHERE vod_director LIKE '%{term}%' LIMIT 200;"

    # Generic full-text-ish search across name, content, actor, tags
    terms = _terms_from_question(question)
    if not terms:
        return "SELECT id, vod_name, vod_remarks FROM sakura_movdetail LIMIT 50;"

    like_clauses = []
    for t in terms[:6]:
        esc = t.replace("'", "''")
        like_clauses.append(f"vod_name LIKE '%{esc}%'")
        like_clauses.append(f"vod_content LIKE '%{esc}%'")
        like_clauses.append(f"vod_actor LIKE '%{esc}%'")
        like_clauses.append(f"vod_tag LIKE '%{esc}%'")

    where = " OR ".join(like_clauses)
    return f"SELECT * FROM sakura_movdetail WHERE ({where}) LIMIT 200;"


def execute_sql(sql: str):
    try:
        res = db.session.execute(text(sql))
        rows = [dict(row) for row in res.mappings().all()]
        return rows, None
    except Exception as e:
        return [], str(e)


def refine_sql_if_needed(question: str, sql_v1: str, rows_v1: List[dict]) -> (str, str):
    """Very small reflection step: if v1 returned no rows, broaden the search.

    Returns (feedback, sql_v2)
    """
    if rows_v1:
        return "V1 returned results; no refinement applied.", sql_v1

    # If Ollama is configured, ask it to propose a refined SQL using the original SQL and empty results
    ollama_url = os.environ.get('OLLAMA_URL')
    ollama_model = os.environ.get('OLLAMA_MODEL', 'gpt-4o')
    if ollama_url:
        prompt = f"""
You are a SQL reviewer. The user asked: {question}\n
The original SQL was: {sql_v1}\n
When executed it returned no rows. Propose a refined SQL query (for MySQL) that is more permissive or fixes likely issues (typos, missing LIKE, broaden fields).
Respond ONLY with the refined SQL query. If you think the original is fine, repeat it exactly.
"""
        try:
            resp = requests.post(
                f"{ollama_url.rstrip('/')}/chat",
                json={
                    "model": ollama_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 1024,
                },
                timeout=10,
            )
            if resp.ok:
                data = resp.json()
                choices = data.get('choices') or data.get('results')
                if choices and len(choices) > 0:
                    c0 = choices[0]
                    msg = c0.get('message') if isinstance(c0, dict) else None
                    text_out = None
                    if isinstance(msg, dict):
                        text_out = msg.get('content')
                    elif isinstance(c0, str):
                        text_out = c0
                    if not text_out:
                        text_out = data.get('text') or data.get('output')
                    if text_out:
                        text_out = re.sub(r"^```sql\n|```$", "", text_out.strip(), flags=re.I)
                        return "Refined by Ollama.", text_out
        except Exception:
            pass

    # broaden into a more permissive search
    terms = _terms_from_question(question)
    if not terms:
        return "No terms detected in question; returning default list.", "SELECT id, vod_name, vod_remarks FROM sakura_movdetail LIMIT 50;"

    # broader: search also in vod_blurb, vod_plot_name, vod_plot_detail
    like_clauses = []
    for t in terms[:8]:
        esc = t.replace("'", "''")
        for c in ("vod_name", "vod_content", "vod_actor", "vod_tag", "vod_blurb", "vod_plot_name", "vod_plot_detail"):
            like_clauses.append(f"{c} LIKE '%{esc}%'")

    where = " OR ".join(like_clauses)
    sql_v2 = f"SELECT * FROM sakura_movdetail WHERE ({where}) LIMIT 500;"
    return "V1 returned no rows; broadened search across more fields.", sql_v2


@ai_search_bp.route('/ai_search', methods=['POST'])
def ai_search():
    """POST JSON {"question": "..."} -> returns generated SQL, execution results, and refined results if applied.

    The endpoint uses a simple heuristic SQL generator so it works without an LLM key.
    """
    body = request.json or {}
    question = body.get('question')
    if not question:
        return jsonify(dict(code=400, msg='missing question')), 400

    schema = _get_schema_for_movdetail()

    # 1) Generate SQL V1
    sql_v1 = generate_sql(question, schema)

    # 2) Execute V1
    rows_v1, err = execute_sql(sql_v1)
    if err:
        return jsonify(dict(code=500, msg='sql execution error', detail=err, sql=sql_v1)), 500

    # 3) Reflect and possibly refine
    feedback, sql_v2 = refine_sql_if_needed(question, sql_v1, rows_v1)

    # If sql_v2 is same as sql_v1, we can return v1 results; otherwise execute v2
    rows_v2 = None
    if sql_v2 and sql_v2.strip() != sql_v1.strip():
        rows_v2, err2 = execute_sql(sql_v2)
        if err2:
            return jsonify(dict(code=500, msg='sql execution error (v2)', detail=err2, sql=sql_v2)), 500

    return jsonify(dict(
        code=200,
        question=question,
        schema=schema,
        sql_v1=sql_v1,
        result_v1=rows_v1,
        feedback=feedback,
        sql_v2=sql_v2 if sql_v2 and sql_v2.strip() != sql_v1.strip() else None,
        result_v2=rows_v2,
    ))
