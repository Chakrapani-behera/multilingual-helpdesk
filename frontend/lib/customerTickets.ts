export interface SavedCustomerTicket {
  ticket_number: string;
  email: string;
}

const STORAGE_KEY = "customer_tickets";

// Read saved ticket references.
export function getSavedCustomerTickets(): SavedCustomerTicket[] {
  if (typeof window === "undefined") {
    return [];
  }

  try {
    const storedData = localStorage.getItem(STORAGE_KEY);

    if (!storedData) {
      return [];
    }

    const tickets: unknown = JSON.parse(storedData);

    if (!Array.isArray(tickets)) {
      return [];
    }

    return tickets.filter(
      (ticket): ticket is SavedCustomerTicket =>
        typeof ticket.ticket_number === "string" &&
        typeof ticket.email === "string"
    );
  } catch {
    return [];
  }
}

// Save a newly submitted ticket.
export function saveCustomerTicket(
  ticketNumber: string,
  email: string
): void {
  if (typeof window === "undefined") {
    return;
  }

  const existingTickets = getSavedCustomerTickets();

  const newTicket: SavedCustomerTicket = {
    ticket_number: ticketNumber,
    email: email.trim().toLowerCase(),
  };

  // Avoid saving duplicate ticket references.
  const updatedTickets = [
    newTicket,
    ...existingTickets.filter(
      (ticket) =>
        !(
          ticket.ticket_number === newTicket.ticket_number &&
          ticket.email.toLowerCase() === newTicket.email
        )
    ),
  ];

  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(updatedTickets)
  );
}