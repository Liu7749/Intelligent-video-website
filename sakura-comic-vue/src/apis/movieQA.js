import { service } from '../request'

/**
 * Movie QA API - Ask questions about a movie
 * @param {number|string} movieId - Movie ID
 * @param {string} question - User's question
 * @returns {Promise} API response with answer
 */
export const movieQA = (movieId, question) => {
  return service.post(`/movies/${movieId}/qa`, {
    question
  })
}

/**
 * Get movie details
 * @param {number|string} movieId - Movie ID
 * @returns {Promise} Movie details
 */
export const getMovieDetail = (movieId) => {
  return service.get(`/movies/${movieId}`)
}

/**
 * List all movies
 * @param {Object} params - Query parameters
 * @returns {Promise} List of movies
 */
export const listMovies = (params = {}) => {
  return service.get('/movies', { params })
}
