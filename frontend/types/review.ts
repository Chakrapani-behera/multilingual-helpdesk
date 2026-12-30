
export type ReviewAction = "confirm" | "correct";

export type ReviewLanguage = "english" | "hindi" | "bangla";

export type ReviewScript = "latin" | "devanagari" | "bengali";

export type ReviewCategory =
  | "security"
  | "billing"
  | "account"
  | "technical"
  | "other";

export type ReviewUrgency = "low" | "medium" | "high";

export interface TicketReview {
  action: ReviewAction;
  corrected_language?: ReviewLanguage | null;
  corrected_script?: ReviewScript | null;
  corrected_category?: ReviewCategory | null;
  corrected_urgency?: ReviewUrgency | null;
  corrected_queue_id?: number | null;
}

export interface TicketReviewResponse {
  message: string;
  ticket_id: number;
  review_status: "confirmed" | "corrected";
  current_queue_id: number;
  feedback_id: number;
}
