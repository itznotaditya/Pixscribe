import axios from 'axios'

const API_BASE_URL = 'http://localhost:5000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const generateCaption = async (data) => {
  try {
    const response = await api.post('/api/caption/instagram', data)
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to generate caption')
  }
}

export const describeImage = async (data) => {
  try {
    const response = await api.post('/api/caption/instagram/describe', data)
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to describe image')
  }
}

export const getAvailableTones = async () => {
  try {
    const response = await api.get('/api/caption/instagram/tones')
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to fetch tones')
  }
}

export const checkHealth = async () => {
  try {
    const response = await api.get('/health')
    return response.data
  } catch (error) {
    throw new Error('Backend server is not responding')
  }
}

// Phase 2: Text-to-Speech
export const convertTextToSpeech = async (text, options = {}) => {
  try {
    const response = await api.post('/api/tts/convert', {
      text,
      language: options.language || 'en',
      slow: options.slow || false,
      remove_hashtags: options.remove_hashtags !== false,
      remove_emojis: options.remove_emojis !== false
    })
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to convert text to speech')
  }
}

export const getTTSLanguages = async () => {
  try {
    const response = await api.get('/api/tts/languages')
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to fetch TTS languages')
  }
}

// Phase 3: Interactive Edit
export const editCaption = async (caption, instruction, editType = 'custom') => {
  try {
    const response = await api.post('/api/caption/edit', {
      caption,
      instruction,
      edit_type: editType
    })
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to edit caption')
  }
}

export const suggestImprovements = async (caption, context = null) => {
  try {
    const response = await api.post('/api/caption/suggest', {
      caption,
      context
    })
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to get suggestions')
  }
}

export const getEditTypes = async () => {
  try {
    const response = await api.get('/api/caption/edit/types')
    return response.data
  } catch (error) {
    throw new Error(error.response?.data?.error || 'Failed to fetch edit types')
  }
}
