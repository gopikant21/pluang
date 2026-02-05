// API Types for HR Buddy
export interface ChatMessage {
  message: string;
  user_id?: string;
}

export interface AgentResponse {
  intent: string;
  confidence: number;
  parameters: Record<string, any>;
  response_text?: string;
  requires_action: boolean;
}

export interface LeaveBalance {
  casual_leave: number;
  sick_leave: number;
  vacation_leave: number;
  total_used: number;
}

export interface LeaveApplication {
  from_date: string;
  to_date: string;
  leave_type: string;
  duration: string;
  reason?: string;
}

export interface Holiday {
  date: string;
  name: string;
  type?: string;
}

export interface ChatUIMessage {
  id: string;
  text: string;
  sender: "user" | "bot";
  timestamp: Date;
  intent?: string;
  confidence?: number;
  isLoading?: boolean;
  actions?: Array<{
    label: string;
    action: string;
    data?: any;
  }>;
}

export type MessageType = "text" | "quick-reply" | "action-card";

export interface QuickReply {
  label: string;
  value: string;
}
