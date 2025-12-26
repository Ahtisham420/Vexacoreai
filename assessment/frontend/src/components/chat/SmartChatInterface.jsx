/**
 * VexaCore AI - Smart Chat Interface Component
 * Test 2: Advanced React Component System
 * 
 * A comprehensive chat interface with real-time messaging, smart input handling,
 * and advanced features for the VexaCore AI platform.
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import {
  PaperAirplaneIcon,
  DocumentArrowUpIcon,
  ClipboardDocumentIcon,
  ArrowPathIcon,
  ChatBubbleLeftRightIcon,
  CurrencyDollarIcon,
  ClockIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

// Message types
const MESSAGE_TYPES = {
  USER: 'user',
  AI: 'ai',
  SYSTEM: 'system'
};

// Component for individual message
const Message = ({ 
  message, 
  onCopy, 
  onRegenerate, 
  isLastMessage,
  userPlan 
}) => {
  const [isCopied, setIsCopied] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setIsCopied(true);
      onCopy && onCopy(message.id);
      setTimeout(() => setIsCopied(false), 2000);
    } catch (error) {
      console.error('Failed to copy message:', error);
    }
  };

  const handleRegenerate = async () => {
    if (isRegenerating) return;
    
    setIsRegenerating(true);
    try {
      await onRegenerate(message.id);
    } catch (error) {
      console.error('Failed to regenerate message:', error);
    } finally {
      setIsRegenerating(false);
    }
  };

  const getMessageStyles = () => {
    const baseStyles = "max-w-3xl mx-auto mb-4 p-4 rounded-lg shadow-sm";
    
    switch (message.type) {
      case MESSAGE_TYPES.USER:
        return `${baseStyles} ml-auto bg-blue-500 text-white`;
      case MESSAGE_TYPES.AI:
        return `${baseStyles} mr-auto bg-white border border-gray-200`;
      case MESSAGE_TYPES.SYSTEM:
        return `${baseStyles} bg-gray-100 text-gray-600 text-center`;
      default:
        return baseStyles;
    }
  };

  const renderContent = () => {
    if (message.type === MESSAGE_TYPES.AI) {
      return (
        <ReactMarkdown
          components={{
            code({ node, inline, className, children, ...props }) {
              const match = /language-(\w+)/.exec(className || '');
              return !inline && match ? (
                <SyntaxHighlighter
                  style={tomorrow}
                  language={match[1]}
                  PreTag="div"
                  {...props}
                >
                  {String(children).replace(/\n$/, '')}
                </SyntaxHighlighter>
              ) : (
                <code className={className} {...props}>
                  {children}
                </code>
              );
            }
          }}
        >
          {message.content}
        </ReactMarkdown>
      );
    }
    
    return <div className="whitespace-pre-wrap">{message.content}</div>;
  };

  return (
    <div className={getMessageStyles()}>
      {/* Message Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-2">
          {message.type === MESSAGE_TYPES.AI && (
            <div className="flex items-center space-x-1">
              <ChatBubbleLeftRightIcon className="w-4 h-4 text-green-500" />
              <span className="text-sm font-medium text-gray-700">
                {message.model || 'AI Assistant'}
              </span>
            </div>
          )}
          {message.type === MESSAGE_TYPES.USER && (
            <span className="text-sm font-medium">You</span>
          )}
          {message.type === MESSAGE_TYPES.SYSTEM && (
            <ExclamationTriangleIcon className="w-4 h-4 text-yellow-500" />
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          {message.timestamp && (
            <span className="text-xs text-gray-500">
              {new Date(message.timestamp).toLocaleTimeString()}
            </span>
          )}
          
          {/* Message Actions */}
          <div className="flex items-center space-x-1">
            {message.type === MESSAGE_TYPES.AI && (
              <button
                onClick={handleRegenerate}
                disabled={isRegenerating}
                className="p-1 text-gray-400 hover:text-blue-500 transition-colors disabled:opacity-50"
                title="Regenerate response"
              >
                <ArrowPathIcon className={`w-4 h-4 ${isRegenerating ? 'animate-spin' : ''}`} />
              </button>
            )}
            
            <button
              onClick={handleCopy}
              className="p-1 text-gray-400 hover:text-green-500 transition-colors"
              title={isCopied ? 'Copied!' : 'Copy message'}
            >
              <ClipboardDocumentIcon className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Message Content */}
      <div className="prose prose-sm max-w-none">
        {renderContent()}
      </div>

      {/* Message Metadata */}
      {message.type === MESSAGE_TYPES.AI && message.metadata && (
        <div className="mt-3 pt-3 border-t border-gray-100">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <div className="flex items-center space-x-4">
              <span className="flex items-center space-x-1">
                <ClockIcon className="w-3 h-3" />
                <span>{message.metadata.processing_time}s</span>
              </span>
              <span className="flex items-center space-x-1">
                <ChatBubbleLeftRightIcon className="w-3 h-3" />
                <span>{message.metadata.tokens_used} tokens</span>
              </span>
            </div>
            <span className="flex items-center space-x-1">
              <CurrencyDollarIcon className="w-3 h-3" />
              <span>${message.metadata.cost_usd}</span>
            </span>
          </div>
        </div>
      )}
    </div>
  );
};

// File upload component
const FileUpload = ({ onFileSelect, disabled }) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      onFileSelect(files[0]);
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      onFileSelect(file);
    }
  };

  return (
    <div
      className={`relative border-2 border-dashed rounded-lg p-4 text-center transition-colors ${
        isDragOver 
          ? 'border-blue-400 bg-blue-50' 
          : 'border-gray-300 hover:border-gray-400'
      } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => !disabled && fileInputRef.current?.click()}
    >
      <DocumentArrowUpIcon className="w-8 h-8 mx-auto text-gray-400 mb-2" />
      <p className="text-sm text-gray-600">
        Drag and drop a file here, or click to select
      </p>
      <p className="text-xs text-gray-500 mt-1">
        Supports: .txt, .md, .py, .js, .json (max 5MB)
      </p>
      <input
        ref={fileInputRef}
        type="file"
        className="hidden"
        onChange={handleFileSelect}
        accept=".txt,.md,.py,.js,.json"
        disabled={disabled}
      />
    </div>
  );
};

// Main chat interface component
const SmartChatInterface = ({
  sessionId,
  userId,
  userPlan,
  onNewMessage,
  messages = [],
  isLoading = false
}) => {
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [showFileUpload, setShowFileUpload] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [sessionStats, setSessionStats] = useState({
    messageCount: 0,
    totalTokens: 0,
    totalCost: 0
  });

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [inputValue]);

  // Calculate session statistics
  useEffect(() => {
    const stats = messages.reduce((acc, message) => {
      if (message.type === MESSAGE_TYPES.AI && message.metadata) {
        acc.totalTokens += message.metadata.tokens_used || 0;
        acc.totalCost += message.metadata.cost_usd || 0;
      }
      return acc;
    }, { messageCount: messages.length, totalTokens: 0, totalCost: 0 });
    
    setSessionStats(stats);
  }, [messages]);

  // Handle input change with character limit warning
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);
    
    // Show typing indicator for AI responses
    if (value.length > 0) {
      setIsTyping(true);
    } else {
      setIsTyping(false);
    }
  };

  // Handle file selection
  const handleFileSelect = (file) => {
    if (file.size > 5 * 1024 * 1024) { // 5MB limit
      alert('File size must be less than 5MB');
      return;
    }
    
    setSelectedFile(file);
    setShowFileUpload(false);
    
    // Auto-append file content to input
    const reader = new FileReader();
    reader.onload = (e) => {
      const content = e.target.result;
      setInputValue(prev => prev + `\n\nFile: ${file.name}\n${content}`);
    };
    reader.readAsText(file);
  };

  // Handle message submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!inputValue.trim() || isLoading) return;

    const messageData = {
      id: Date.now(),
      type: MESSAGE_TYPES.USER,
      content: inputValue.trim(),
      timestamp: new Date().toISOString(),
      userId,
      sessionId
    };

    // Add file info if present
    if (selectedFile) {
      messageData.file = {
        name: selectedFile.name,
        size: selectedFile.size,
        type: selectedFile.type
      };
    }

    try {
      // Call parent handler
      await onNewMessage(messageData);
      
      // Clear input and file
      setInputValue('');
      setSelectedFile(null);
      setIsTyping(false);
      
      // Reset textarea height
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    } catch (error) {
      console.error('Failed to send message:', error);
      // Show error message
      const errorMessage = {
        id: Date.now(),
        type: MESSAGE_TYPES.SYSTEM,
        content: 'Failed to send message. Please try again.',
        timestamp: new Date().toISOString()
      };
      await onNewMessage(errorMessage);
    }
  };

  // Handle message regeneration
  const handleRegenerate = async (messageId) => {
    try {
      // Find the message to regenerate
      const messageIndex = messages.findIndex(m => m.id === messageId);
      if (messageIndex === -1) return;

      // Get the previous user message
      const userMessage = messages[messageIndex - 1];
      if (!userMessage || userMessage.type !== MESSAGE_TYPES.USER) return;

      // Call API to regenerate response
      const response = await axios.post('/api/v1/ai/query', {
        query: userMessage.content,
        user_id: userId,
        session_id: sessionId
      });

      const regeneratedMessage = {
        id: Date.now(),
        type: MESSAGE_TYPES.AI,
        content: response.data.response,
        timestamp: new Date().toISOString(),
        model: response.data.model_used,
        metadata: {
          tokens_used: response.data.tokens_used,
          cost_usd: response.data.cost_usd,
          processing_time: response.data.processing_time
        }
      };

      // Replace the old message
      const updatedMessages = [...messages];
      updatedMessages[messageIndex] = regeneratedMessage;
      
      // Call parent handler to update messages
      await onNewMessage(regeneratedMessage, true);
    } catch (error) {
      console.error('Failed to regenerate message:', error);
    }
  };

  // Handle message copy
  const handleCopy = (messageId) => {
    console.log(`Message ${messageId} copied to clipboard`);
  };

  // Get character count warning
  const getCharacterWarning = () => {
    const count = inputValue.length;
    if (count > 1000) {
      return { show: true, color: 'text-red-500', message: `${count}/1000 characters` };
    } else if (count > 800) {
      return { show: true, color: 'text-yellow-500', message: `${count}/1000 characters` };
    }
    return { show: false };
  };

  const characterWarning = getCharacterWarning();

  return (
    <div className="flex flex-col h-full bg-gray-50">
      {/* Session Header */}
      <div className="bg-white border-b border-gray-200 p-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">
              Session: {sessionId}
            </h2>
            <p className="text-sm text-gray-500">
              Plan: {userPlan.charAt(0).toUpperCase() + userPlan.slice(1)}
            </p>
          </div>
          
          {/* Session Statistics */}
          <div className="flex items-center space-x-4 text-sm text-gray-600">
            <div className="flex items-center space-x-1">
              <ChatBubbleLeftRightIcon className="w-4 h-4" />
              <span>{sessionStats.messageCount} messages</span>
            </div>
            <div className="flex items-center space-x-1">
              <ChatBubbleLeftRightIcon className="w-4 h-4" />
              <span>{sessionStats.totalTokens} tokens</span>
            </div>
            <div className="flex items-center space-x-1">
              <CurrencyDollarIcon className="w-4 h-4" />
              <span>${sessionStats.totalCost.toFixed(4)}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center py-12">
            <ChatBubbleLeftRightIcon className="w-12 h-12 mx-auto text-gray-400 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              Start a conversation
            </h3>
            <p className="text-gray-500">
              Ask me anything! I can help with coding, writing, analysis, and more.
            </p>
          </div>
        ) : (
          messages.map((message, index) => (
            <Message
              key={message.id}
              message={message}
              onCopy={handleCopy}
              onRegenerate={handleRegenerate}
              isLastMessage={index === messages.length - 1}
              userPlan={userPlan}
            />
          ))
        )}
        
        {/* Loading indicator */}
        {isLoading && (
          <div className="max-w-3xl mx-auto mb-4 p-4 bg-white border border-gray-200 rounded-lg shadow-sm">
            <div className="flex items-center space-x-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
              <span className="text-gray-600">AI is thinking...</span>
            </div>
          </div>
        )}
        
        {/* Typing indicator */}
        {isTyping && !isLoading && (
          <div className="max-w-3xl mx-auto mb-4 p-4 bg-white border border-gray-200 rounded-lg shadow-sm">
            <div className="flex items-center space-x-2">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
              <span className="text-gray-600">You are typing...</span>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 p-4">
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* File Upload */}
          {showFileUpload && (
            <FileUpload
              onFileSelect={handleFileSelect}
              disabled={isLoading}
            />
          )}
          
          {/* Input Field */}
          <div className="relative">
            <textarea
              ref={textareaRef}
              value={inputValue}
              onChange={handleInputChange}
              placeholder="Type your message here..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={1}
              maxLength={2000}
              disabled={isLoading}
            />
            
            {/* Character count */}
            {characterWarning.show && (
              <div className={`absolute bottom-2 right-2 text-xs ${characterWarning.color}`}>
                {characterWarning.message}
              </div>
            )}
          </div>
          
          {/* Action Buttons */}
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <button
                type="button"
                onClick={() => setShowFileUpload(!showFileUpload)}
                disabled={isLoading}
                className="p-2 text-gray-400 hover:text-blue-500 transition-colors disabled:opacity-50"
                title="Attach file"
              >
                <DocumentArrowUpIcon className="w-5 h-5" />
              </button>
              
              {selectedFile && (
                <span className="text-sm text-gray-600">
                  📎 {selectedFile.name}
                </span>
              )}
            </div>
            
            <button
              type="submit"
              disabled={!inputValue.trim() || isLoading}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <PaperAirplaneIcon className="w-4 h-4" />
              <span>Send</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SmartChatInterface; 