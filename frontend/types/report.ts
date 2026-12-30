export interface LanguageTicketCount {
  language: string | null;
  ticket_count: number;
}

export interface CategoryTicketCount {
  category: string | null;
  ticket_count: number;
}

export interface TicketVolume {
  by_language: LanguageTicketCount[];
  by_category: CategoryTicketCount[];
}

export interface RoutingAccuracyReport {
  total_evaluated: number;
  correct_predictions: number;
  incorrect_predictions: number;
  routing_accuracy_percentage: number | null;
}

export interface ResponseTimeReport {
  tickets_with_first_response: number;
  tickets_resolved: number;
  average_first_response_seconds: number | null;
  average_resolution_seconds: number | null;
}
export interface LanguageAccuracyItem {
  language: string;
  total_evaluated: number;
  correct_predictions: number;
  incorrect_predictions: number;
  accuracy_percentage: number | null;
}

export interface LanguageAccuracyReport {
  by_language: LanguageAccuracyItem[];
}