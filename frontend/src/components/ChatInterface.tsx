import React, { useState, useEffect, useRef } from "react";
import { AnimatePresence } from "framer-motion";
import { useChatStore } from "@/store/chatStore";
import { useChat, useHealthCheck } from "@/hooks/useChat";
import { MessageBubble } from "./MessageBubble";
import { ChatInput } from "./ChatInput";
import { ChatHeader } from "./ChatHeader";
import { QuickReplies } from "./QuickReplies";
import { TypingIndicator } from "./TypingIndicator";

export const ChatInterface: React.FC = () => {
  const {
    messages,
    isTyping,
    quickReplies,
    isConnected,
    addMessage,
    setQuickReplies,
  } = useChatStore();

  const { sendMessage, isLoading } = useChat();
  const [inputValue, setInputValue] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Health check to monitor connection
  useHealthCheck();

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  // Handle sending messages
  const handleSend = () => {
    if (!inputValue.trim() || isLoading) return;

    const message = inputValue.trim();
    setInputValue("");

    // Hide quick replies after user sends a message
    setQuickReplies([]);

    // Send to backend
    sendMessage({
      message,
      user_id: "demo-user",
    });
  };

  // Handle quick reply selection
  const handleQuickReply = (value: string) => {
    setInputValue(value);
    handleSend();
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <ChatHeader isConnected={isConnected} />

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Message List */}
        <div className="max-w-4xl mx-auto">
          <AnimatePresence>
            {messages.map((message) => (
              <MessageBubble key={message.id} message={message} />
            ))}
          </AnimatePresence>

          {/* Typing Indicator */}
          <AnimatePresence>{isTyping && <TypingIndicator />}</AnimatePresence>
        </div>

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Replies */}
      <QuickReplies
        replies={quickReplies}
        onSelect={handleQuickReply}
        isVisible={!isLoading && !isTyping && quickReplies.length > 0}
      />

      {/* Input Area */}
      <ChatInput
        value={inputValue}
        onChange={setInputValue}
        onSend={handleSend}
        isLoading={isLoading}
        placeholder={
          isConnected ? "Type your message..." : "Waiting for connection..."
        }
      />
    </div>
  );
};
