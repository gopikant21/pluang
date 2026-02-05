'use client';

import { ChatInterface } from '@/components/ChatInterface';
import { motion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { Bot, MessageCircle, Shield, Zap } from 'lucide-react';

export default function HomePage() {
  const [showChat, setShowChat] = useState(false);

  // Auto-open chat after brief delay for better UX
  useEffect(() => {
    const timer = setTimeout(() => {
      setShowChat(true);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  if (showChat) {
    return <ChatInterface />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-primary-100 relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute top-0 -left-4 w-72 h-72 bg-primary-300 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob"></div>
      <div className="absolute top-0 -right-4 w-72 h-72 bg-primary-400 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-2000"></div>
      <div className="absolute -bottom-8 left-20 w-72 h-72 bg-primary-200 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-4000"></div>

      {/* Main content */}
      <div className="relative z-10 flex flex-col items-center justify-center min-h-screen px-4">
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-center max-w-4xl mx-auto"
        >
          {/* Logo/Icon */}
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: 'spring', stiffness: 200 }}
            className="w-20 h-20 bg-primary-500 rounded-full flex items-center justify-center mx-auto mb-6"
          >
            <Bot size={40} className="text-white" />
          </motion.div>

          {/* Title */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="text-5xl md:text-6xl font-bold text-gray-900 mb-4"
          >
            Meet{' '}
            <span className="gradient-text">
              HR Buddy
            </span>
          </motion.h1>

          {/* Subtitle */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="text-xl text-gray-600 mb-8 leading-relaxed"
          >
            Your intelligent HR assistant powered by AI. Get instant help with leave applications,
            policy questions, holiday schedules, and more.
          </motion.p>

          {/* Features Grid */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.8 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8"
          >
            <div className="glass rounded-xl p-6">
              <MessageCircle className="w-8 h-8 text-primary-500 mb-3 mx-auto" />
              <h3 className="font-semibold text-gray-900 mb-2">Smart Conversations</h3>
              <p className="text-sm text-gray-600">Natural language understanding for seamless HR interactions</p>
            </div>
            
            <div className="glass rounded-xl p-6">
              <Zap className="w-8 h-8 text-primary-500 mb-3 mx-auto" />
              <h3 className="font-semibold text-gray-900 mb-2">Instant Responses</h3>
              <p className="text-sm text-gray-600">Get immediate answers to your HR queries 24/7</p>
            </div>
            
            <div className="glass rounded-xl p-6">
              <Shield className="w-8 h-8 text-primary-500 mb-3 mx-auto" />
              <h3 className="font-semibold text-gray-900 mb-2">Secure & Private</h3>
              <p className="text-sm text-gray-600">Your data is protected with enterprise-grade security</p>
            </div>
          </motion.div>

          {/* CTA Button */}
          <motion.button
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 1, type: 'spring', stiffness: 200 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setShowChat(true)}
            className="bg-primary-500 hover:bg-primary-600 text-white font-semibold py-4 px-8 rounded-full text-lg shadow-lg hover:shadow-xl transition-all duration-300"
          >
            Start Chatting Now
          </motion.button>

          {/* Quick stats */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 1.2 }}
            className="mt-12 text-center"
          >
            <p className="text-sm text-gray-500 mb-4">Trusted by employees worldwide</p>
            <div className="flex justify-center gap-8 text-sm">
              <div>
                <span className="font-bold text-primary-600">99.9%</span>
                <span className="text-gray-600 ml-1">Uptime</span>
              </div>
              <div>
                <span className="font-bold text-primary-600">24/7</span>
                <span className="text-gray-600 ml-1">Available</span>
              </div>
              <div>
                <span className="font-bold text-primary-600"> 2s</span>
                <span className="text-gray-600 ml-1">Response</span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
}