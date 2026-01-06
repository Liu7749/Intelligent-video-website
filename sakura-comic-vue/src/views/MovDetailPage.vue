<template>
  <div class="detail-page">
    <MovDetail :vod_id="vod_id"/>
    <MovieQA :movie-id="vod_id" />
    <CommentVue :vod_id="vod_id"/>
    <el-backtop :right="50" :bottom="80" />
  </div>
</template>

<script>
// 详情页
import MovDetail from '../components/MovDetail.vue'
import CommentVue from '../components/Comments.vue'
import MovieQA from '../components/MovieQA.vue'

export default {
  name: 'MovDetailPage',
  props: {
        vod_id: String
    },
  components: {
    MovDetail,
    CommentVue,
    MovieQA
  }
}
</script>

<style scoped>
.detail-page {
  padding: 0 20px;
}
</style>
