import React from "react";
import { motion } from "framer-motion";
import { formatTime } from "@/lib/utils";
import { ChatUIMessage } from "@/types";
import { User, Bot, Clock } from "lucide-react";

interface MessageBubbleProps {
  message: ChatUIMessage;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const isUser = message.sender === "user";
  const isBot = message.sender === "bot";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`flex items-start gap-3 ${isUser ? "flex-row-reverse" : "flex-row"} mb-4`}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser ? "bg-primary-500 text-white" : "bg-gray-100 text-gray-600"
        }`}
      >
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      {/* Message Content */}
      <div
        className={`flex flex-col max-w-xs sm:max-w-md ${isUser ? "items-end" : "items-start"}`}
      >
        {/* Message Bubble */}
        <div
          className={`px-4 py-2 rounded-2xl relative ${
            isUser
              ? "bg-primary-500 text-white rounded-br-md"
              : "bg-gray-100 text-gray-800 rounded-bl-md"
          }`}
        >
          {message.isLoading ? (
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
              <div
                className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                style={{ animationDelay: "0.1s" }}
              ></div>
              <div
                className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                style={{ animationDelay: "0.2s" }}
              ></div>
            </div>
          ) : (
            <p className="text-sm leading-relaxed whitespace-pre-wrap">
              {message.text}
            </p>
          )}
        </div>

        {/* Timestamp and Intent Info */}
        <div
          className={`flex items-center gap-1 mt-1 text-xs text-gray-500 ${isUser ? "flex-row-reverse" : "flex-row"}`}
        >
          <Clock size={12} />
          <span>{formatTime(message.timestamp)}</span>
          {message.intent && message.confidence && (
            <span className="text-primary-600">
              • {message.intent} ({Math.round(message.confidence * 100)}%)
            </span>
          )}
        </div>

        {/* Action Buttons */}
        {message.actions && message.actions.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-2">
            {message.actions.map((action, index) => (
              <motion.button
                key={index}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="px-3 py-1 text-xs bg-primary-100 text-primary-700 rounded-full hover:bg-primary-200 transition-colors"
                onClick={() => {
                  // Handle action click
                  console.log("Action clicked:", action);
                }}
              >
                {action.label}
              </motion.button>
            ))}
          </div>
        )}
      </div>
    </motion.div>
  );
};
