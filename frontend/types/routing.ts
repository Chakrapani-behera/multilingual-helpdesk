export type ConditionType =
  | "category"
  | "confidence"
  | "all";

export type Urgency = "low" | "medium" | "high";

export interface QueueSummary {
  id: number;
  name: string;
}

export interface RoutingRule {
  id: number;
  name: string;
  rule_order: number;
  condition_type: ConditionType;
  conditions: Record<string, string | number>;
  queue_id: number;
  set_urgency: Urgency | null;
  is_active: boolean;
  queue: QueueSummary;
}

export interface RoutingRuleCreate {
  name: string;
  rule_order: number;
  condition_type: ConditionType;
  conditions: Record<string, string | number>;
  queue_id: number;
  set_urgency: Urgency | null;
}

export interface RoutingRuleStatus {
  is_active: boolean;
}