export interface Queue {
  id: number;
  name: string;
}

export interface Ticket {
  id: number;
  ticket_number: string;
  customer_name: string;
  customer_email: string;
  language: string | null;
  script: string | null;
  category: string | null;
  urgency: string | null;
  confidence: number | null;
  status: string;
  queue: Queue;
  created_at: string;
  // SLA information
  first_response_due_at: string | null;
  resolution_due_at: string | null;
  first_response_sla_status: string | null;
  resolution_sla_status: string | null;
  first_response_remaining_seconds: number | null;
  resolution_remaining_seconds: number | null;
 
  // Classification processing status
  classification_status: string;
}

export interface TicketFilters {
  status: string;
  queueId: string;
}

export interface TicketMessage {
  id: number;
  sender_type: string;
  sender_id: number | null;
  content: string;
  is_internal: boolean;
  created_at: string;
}

export interface TicketDetail extends Ticket {
  messages: TicketMessage[];
}