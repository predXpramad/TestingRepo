const rawBaseUrl =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const API_BASE_URL = rawBaseUrl.replace(/\/+$/, '')

export class ApiError extends Error {
  constructor(message, { status = 0, data = null, isNetworkError = false } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
    this.isNetworkError = isNetworkError
    this.isUnauthorized = status === 401
  }
}

function buildUrl(path) {
  if (/^https?:\/\//i.test(path)) return path
  return `${API_BASE_URL}/${path.replace(/^\/+/, '')}`
}

function parseJson(text) {
  if (!text) return null

  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

function extractErrorMessage(data, status, statusText) {
  const detail = data?.detail

  if (typeof detail === 'string') return detail

  if (Array.isArray(detail)) {
    const messages = detail
      .map((item) => (typeof item === 'string' ? item : item?.msg))
      .filter(Boolean)

    if (messages.length > 0) return messages.join(', ')
  }

  if (detail && typeof detail === 'object') {
    return detail.message || JSON.stringify(detail)
  }

  if (typeof data?.message === 'string') return data.message

  return statusText || `Request failed with status ${status}`
}

export async function request(
  path,
  { method = 'GET', body, headers, signal } = {},
) {
  const requestHeaders = new Headers(headers)
  requestHeaders.set('X-Portal-Source', 'Web-Client')
  requestHeaders.set(
    'X-Request-Timestamp',
    String(Math.floor(Date.now() / 1000)),
  )

  const hasBody = body !== undefined && body !== null
  const isFormData = hasBody && body instanceof FormData

  if (hasBody && !isFormData && !requestHeaders.has('Content-Type')) {
    requestHeaders.set('Content-Type', 'application/json')
  }

  const requestBody = !hasBody
    ? undefined
    : isFormData
      ? body
      : JSON.stringify(body)

  let response

  try {
    response = await fetch(buildUrl(path), {
      method,
      credentials: 'include',
      headers: requestHeaders,
      body: requestBody,
      signal,
    })
  } catch (error) {
    if (error?.name === 'AbortError') throw error

    throw new ApiError(
      'Unable to reach the server. Please check your connection and try again.',
      { isNetworkError: true },
    )
  }

  const text = await response.text()
  const data = parseJson(text)

  if (!response.ok) {
    throw new ApiError(
      extractErrorMessage(data, response.status, response.statusText),
      { status: response.status, data },
    )
  }

  return data
}

export default { request }
