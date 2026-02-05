import React from "react";
import { motion } from "framer-motion";
import { Wifi, WifiOff, Users, Clock } from "lucide-react";

interface ChatHeaderProps {
  isConnected: boolean;
  title?: string;
  subtitle?: string;
}

export const ChatHeader: React.FC<ChatHeaderProps> = ({
  isConnected,
  title = "HR Buddy",
  subtitle = "Always here to help",
}) => {
  return (
    <div className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="flex items-center justify-between">
        {/* Bot Info */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary-500 rounded-full flex items-center justify-center">
            <Users size={20} className="text-white" />
          </div>

          <div>
            <h3 className="font-semibold text-gray-900">{title}</h3>
            <div className="flex items-center gap-2">
              <motion.div
                animate={isConnected ? { scale: [1, 1.2, 1] } : {}}
                transition={{ duration: 2, repeat: Infinity }}
                className={`w-2 h-2 rounded-full ${
                  isConnected ? "bg-green-500" : "bg-red-500"
                }`}
              />
              <span className="text-sm text-gray-600">
                {isConnected ? subtitle : "Reconnecting..."}
              </span>
            </div>
          </div>
        </div>

        {/* Connection Status */}
        <div className="flex items-center gap-2">
          {isConnected ? (
            <Wifi size={20} className="text-green-500" />
          ) : (
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
            >
              <WifiOff size={20} className="text-red-500" />
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
};
