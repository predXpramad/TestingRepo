import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { getTickets } from '../network/ticketsApi'

const STATUS_OPTIONS = [
  { value: '', label: 'All' },
  { value: 'OPEN', label: 'Open' },
  { value: 'IN_PROGRESS', label: 'In Progress' },
  { value: 'RESOLVED', label: 'Resolved' },
]

const STATUS_LABELS = {
  OPEN: 'Open',
  IN_PROGRESS: 'In Progress',
  RESOLVED: 'Resolved',
}

const STATUS_STYLES = {
  OPEN: 'bg-blue-50 text-blue-700 ring-blue-600/20',
  IN_PROGRESS: 'bg-amber-50 text-amber-700 ring-amber-600/20',
  RESOLVED: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
}

const PRIORITY_STYLES = {
  LOW: 'bg-slate-100 text-slate-700 ring-slate-600/20',
  MEDIUM: 'bg-amber-50 text-amber-700 ring-amber-600/20',
  HIGH: 'bg-red-50 text-red-700 ring-red-600/20',
}

const inputClass =
  'mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm focus:border-slate-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-slate-500'

function formatDate(value) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value

  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

function TicketsDashboardPage() {
  const { user } = useAuth()

  const [searchInput, setSearchInput] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [tickets, setTickets] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')
  const [retryCount, setRetryCount] = useState(0)

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchInput.trim())
    }, 400)

    return () => clearTimeout(timer)
  }, [searchInput])

  useEffect(() => {
    let cancelled = false

    async function loadTickets() {
      setIsLoading(true)
      setError('')

      try {
        const data = await getTickets({
          status: statusFilter,
          search: debouncedSearch,
        })

        if (!cancelled) {
          setTickets(data?.items ?? [])
        }
      } catch (requestError) {
        if (!cancelled) {
          setTickets([])
          setError(
            requestError?.message ||
              'Unable to load tickets. Please try again.',
          )
        }
      } finally {
        if (!cancelled) setIsLoading(false)
      }
    }

    loadTickets()

    return () => {
      cancelled = true
    }
  }, [statusFilter, debouncedSearch, retryCount])

  const hasActiveFilters = Boolean(statusFilter || debouncedSearch)

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl flex-col gap-1 px-4 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Vendor Issue &amp; Ticket Portal
            </p>
            <h1 className="text-xl font-semibold text-slate-900">My Tickets</h1>
          </div>
          <p className="text-sm text-slate-600">
            Signed in as{' '}
            <span className="font-medium text-slate-900">
              {user?.full_name || user?.email}
            </span>
          </p>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6">
        <section
          aria-label="Ticket filters"
          className="flex flex-col gap-4 sm:flex-row sm:items-end"
        >
          <div className="flex-1">
            <label
              htmlFor="ticket-search"
              className="block text-sm font-medium text-slate-700"
            >
              Search tickets
            </label>
            <input
              id="ticket-search"
              type="search"
              value={searchInput}
              onChange={(event) => setSearchInput(event.target.value)}
              placeholder="Search by title, description, or ticket code"
              className={inputClass}
            />
          </div>

          <div className="sm:w-56">
            <label
              htmlFor="status-filter"
              className="block text-sm font-medium text-slate-700"
            >
              Status
            </label>
            <select
              id="status-filter"
              value={statusFilter}
              onChange={(event) => setStatusFilter(event.target.value)}
              className={inputClass}
            >
              {STATUS_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </section>

        {isLoading ? (
          <div
            role="status"
            aria-live="polite"
            className="mt-6 space-y-4"
          >
            <span className="sr-only">Loading tickets...</span>
            {[1, 2, 3].map((item) => (
              <div
                key={item}
                aria-hidden="true"
                className="animate-pulse rounded-xl border border-slate-200 bg-white p-5"
              >
                <div className="flex gap-3">
                  <div className="h-4 w-24 rounded bg-slate-200" />
                  <div className="h-4 w-16 rounded bg-slate-200" />
                </div>
                <div className="mt-4 h-5 w-2/3 rounded bg-slate-200" />
                <div className="mt-3 h-4 w-full rounded bg-slate-200" />
                <div className="mt-2 h-4 w-4/5 rounded bg-slate-200" />
              </div>
            ))}
          </div>
        ) : error ? (
          <div
            role="alert"
            className="mt-6 rounded-lg border border-red-200 bg-red-50 p-5 text-red-800"
          >
            <p className="font-medium">Could not load tickets</p>
            <p className="mt-1 text-sm">{error}</p>
            <button
              type="button"
              onClick={() => setRetryCount((count) => count + 1)}
              className="mt-4 rounded-md bg-red-700 px-3 py-2 text-sm font-medium text-white hover:bg-red-800 focus:outline-none focus-visible:ring-2 focus-visible:ring-red-700 focus-visible:ring-offset-2"
            >
              Retry
            </button>
          </div>
        ) : tickets.length === 0 ? (
          <div className="mt-6 rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center">
            <p className="text-slate-700">
              {hasActiveFilters
                ? 'No tickets match your current filters.'
                : 'No tickets yet.'}
            </p>
          </div>
        ) : (
          <ul className="mt-6 space-y-4">
            {tickets.map((ticket) => (
              <li
                key={ticket.id}
                className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="font-mono text-xs font-medium text-slate-500">
                      {ticket.ticket_code}
                    </p>
                    <h2 className="mt-1 break-words text-lg font-semibold text-slate-900">
                      {ticket.title}
                    </h2>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${
                        STATUS_STYLES[ticket.status] ||
                        'bg-slate-100 text-slate-700 ring-slate-600/20'
                      }`}
                    >
                      {STATUS_LABELS[ticket.status] || ticket.status}
                    </span>
                    <span
                      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${
                        PRIORITY_STYLES[ticket.priority] ||
                        'bg-slate-100 text-slate-700 ring-slate-600/20'
                      }`}
                    >
                      Priority: {ticket.priority}
                    </span>
                  </div>
                </div>

                <p className="mt-3 line-clamp-2 break-words text-sm text-slate-600">
                  {ticket.description}
                </p>

                <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-500">
                  {ticket.creator_name && (
                    <span>Created by {ticket.creator_name}</span>
                  )}
                  <span>Created {formatDate(ticket.created_at)}</span>
                </div>
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  )
}

export default TicketsDashboardPage
