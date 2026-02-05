import { apiClient } from "@/lib/utils";
import { ChatMessage, AgentResponse, LeaveBalance, Holiday } from "@/types";

export const hrApi = {
  // Chat with HR Bot
  chat: async (message: ChatMessage): Promise<AgentResponse> => {
    const response = await apiClient.post("/api/v1/chat", message);
    return response.data;
  },

  // Get leave balance
  getLeaveBalance: async (userId?: string): Promise<LeaveBalance> => {
    const response = await apiClient.get("/api/v1/leave-balance", {
      params: { user_id: userId || "anonymous" },
    });
    return response.data;
  },

  // Apply for leave
  applyLeave: async (leaveData: any): Promise<any> => {
    const response = await apiClient.post("/api/v1/apply-leave", leaveData);
    return response.data;
  },

  // Cancel leave
  cancelLeave: async (leaveId: string): Promise<any> => {
    const response = await apiClient.delete(`/api/v1/cancel-leave/${leaveId}`);
    return response.data;
  },

  // Get company holidays
  getHolidays: async (): Promise<{
    holidays: Holiday[];
    total_count: number;
  }> => {
    const response = await apiClient.get("/api/v1/holidays");
    return response.data;
  },

  // Health check
  healthCheck: async (): Promise<any> => {
    const response = await apiClient.get("/api/v1/health");
    return response.data;
  },
};
