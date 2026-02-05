import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { hrApi } from "@/lib/api";
import { ChatMessage, AgentResponse } from "@/types";
import { useChatStore } from "@/store/chatStore";
import { generateId } from "@/lib/utils";
import toast from "react-hot-toast";

// Chat hook
export const useChat = () => {
  const { addMessage, setTyping } = useChatStore();
  const queryClient = useQueryClient();

  const chatMutation = useMutation({
    mutationFn: (message: ChatMessage) => hrApi.chat(message),
    onMutate: async (message) => {
      // Add user message immediately
      addMessage({
        text: message.message,
        sender: "user",
      });

      // Show typing indicator
      setTyping(true);
    },
    onSuccess: (response: AgentResponse) => {
      setTyping(false);

      // Add bot response
      addMessage({
        text: response.response_text || "I received your message.",
        sender: "bot",
        intent: response.intent,
        confidence: response.confidence,
        actions: response.requires_action
          ? [
              {
                label: "View Details",
                action: "view_details",
                data: response.parameters,
              },
            ]
          : undefined,
      });

      // Handle specific intents
      if (response.requires_action) {
        handleActionRequired(response);
      }
    },
    onError: (error) => {
      setTyping(false);
      console.error("Chat error:", error);

      addMessage({
        text: "Sorry, I encountered an error. Please try again.",
        sender: "bot",
      });

      toast.error("Failed to send message");
    },
  });

  const handleActionRequired = (response: AgentResponse) => {
    // Handle different actions based on intent
    switch (response.intent) {
      case "apply_leave":
        if (response.parameters.from_date && response.parameters.to_date) {
          // Trigger leave application
          queryClient.invalidateQueries({ queryKey: ["leave-balance"] });
        }
        break;
      case "check_leave_balance":
        // Refresh leave balance
        queryClient.invalidateQueries({ queryKey: ["leave-balance"] });
        break;
      default:
        break;
    }
  };

  return {
    sendMessage: chatMutation.mutate,
    isLoading: chatMutation.isPending,
    error: chatMutation.error,
  };
};

// Leave balance hook
export const useLeaveBalance = () => {
  return useQuery({
    queryKey: ["leave-balance"],
    queryFn: () => hrApi.getLeaveBalance(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    retry: 2,
  });
};

// Holidays hook
export const useHolidays = () => {
  return useQuery({
    queryKey: ["holidays"],
    queryFn: () => hrApi.getHolidays(),
    staleTime: 24 * 60 * 60 * 1000, // 24 hours
    retry: 1,
  });
};

// Leave application hook
export const useApplyLeave = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: hrApi.applyLeave,
    onSuccess: () => {
      toast.success("Leave application submitted successfully!");
      queryClient.invalidateQueries({ queryKey: ["leave-balance"] });
    },
    onError: (error) => {
      console.error("Leave application error:", error);
      toast.error("Failed to submit leave application");
    },
  });
};

// Health check hook
export const useHealthCheck = () => {
  const { setConnectionStatus } = useChatStore();

  const query = useQuery({
    queryKey: ["health"],
    queryFn: () => hrApi.healthCheck(),
    refetchInterval: 30000, // Check every 30 seconds
    retry: 3,
  });

  // Handle connection status based on query state
  React.useEffect(() => {
    if (query.isSuccess) {
      setConnectionStatus(true);
    } else if (query.isError) {
      setConnectionStatus(false);
    }
  }, [query.isSuccess, query.isError, setConnectionStatus]);

  return query;
};
