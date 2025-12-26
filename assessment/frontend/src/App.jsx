/**
 * VexaCore AI - Main App Component
 * Demonstrates the SmartChatInterface usage
 */

import React, { useState } from 'react';
import SmartChatInterface from './components/chat/SmartChatInterface';

function App() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleNewMessage = async (message, isRegeneration = false) => {
    try {
      if (isRegeneration) {
        // Handle message regeneration
        setMessages(prev => {
          const updated = [...prev];
          const index = updated.findIndex(m => m.id === message.id);
          if (index !== -1) {
            updated[index] = message;
          }
          return updated;
        });
      } else {
        // Add new message
        setMessages(prev => [...prev, message]);

        // If it's a user message, simulate AI response
        if (message.type === 'user') {
          setIsLoading(true);
          
          // Simulate API call to backend
          setTimeout(() => {
            const aiResponse = {
              id: Date.now(),
              type: 'ai',
              content: `This is a simulated AI response to: "${message.content}"\n\n**Features demonstrated:**\n- Markdown rendering\n- Code syntax highlighting\n- Message metadata`,
              timestamp: new Date().toISOString(),
              model: 'gpt-4o',
              metadata: {
                tokens_used: 150,
                cost_usd: 0.00075,
                processing_time: 1.2
              }
            };
            
            setMessages(prev => [...prev, aiResponse]);
            setIsLoading(false);
          }, 2000);
        }
      }
    } catch (error) {
      console.error('Error handling message:', error);
      
      // Add error message
      const errorMessage = {
        id: Date.now(),
        type: 'system',
        content: 'Failed to process message. Please try again.',
        timestamp: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, errorMessage]);
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            VexaCore AI
          </h1>
          <p className="text-lg text-gray-600">
            Advanced AI Chat Interface - Technical Assessment
          </p>
        </header>
        
        <div className="max-w-6xl mx-auto">
          <div className="bg-white rounded-lg shadow-lg overflow-hidden">
            <SmartChatInterface
              sessionId="demo_session_001"
              userId={1}
              userPlan="pro"
              onNewMessage={handleNewMessage}
              messages={messages}
              isLoading={isLoading}
            />
          </div>
        </div>
        
        <footer className="text-center mt-8 text-gray-500">
          <p>VexaCore AI Technical Assessment - Test 2: Advanced React Component System</p>
        </footer>
      </div>
    </div>
  );
}

export default App; 