import { request } from './httpClient'

export function getTickets(filters = {}) {
  const params = new URLSearchParams()

  if (filters.status) params.set('status', filters.status)
  if (filters.search) params.set('search', filters.search)

  const query = params.toString()
  return request(`/tickets${query ? `?${query}` : ''}`)
}

export function createTicket(ticketData) {
  return request('/tickets', {
    method: 'POST',
    body: ticketData,
  })
}

export function updateTicketStatus(ticketId, status) {
  return request(`/tickets/${encodeURIComponent(ticketId)}/status`, {
    method: 'PATCH',
    body: { status },
  })
}
