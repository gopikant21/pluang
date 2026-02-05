import React from "react";
import { motion } from "framer-motion";
import { QuickReply } from "@/types";
import { MessageSquare } from "lucide-react";

interface QuickRepliesProps {
  replies: QuickReply[];
  onSelect: (value: string) => void;
  isVisible: boolean;
}

export const QuickReplies: React.FC<QuickRepliesProps> = ({
  replies,
  onSelect,
  isVisible,
}) => {
  if (!isVisible || replies.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.2 }}
      className="px-4 pb-4"
    >
      <div className="flex items-center gap-2 mb-2">
        <MessageSquare size={16} className="text-gray-500" />
        <span className="text-sm text-gray-600 font-medium">
          Quick replies:
        </span>
      </div>

      <div className="flex flex-wrap gap-2">
        {replies.map((reply, index) => (
          <motion.button
            key={index}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => onSelect(reply.value)}
            className="px-3 py-2 text-sm bg-gray-50 hover:bg-gray-100 border border-gray-200 rounded-full transition-colors"
          >
            {reply.label}
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
};
