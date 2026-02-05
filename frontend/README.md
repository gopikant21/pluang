# HR Buddy Frontend

A modern, responsive chat interface for the HR Buddy AI assistant built with Next.js 14, TypeScript, and Tailwind CSS.

## 🚀 Features

- **Modern Chat Interface** - Clean, WhatsApp-inspired design
- **Real-time Communication** - Instant messaging with typing indicators
- **Smart Quick Replies** - Context-aware quick response buttons
- **Responsive Design** - Works seamlessly on desktop and mobile
- **State Management** - Zustand for efficient state handling
- **API Integration** - TanStack Query for robust data fetching
- **Animations** - Framer Motion for smooth, delightful interactions
- **Type Safety** - Full TypeScript implementation

## 🛠️ Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Data Fetching**: TanStack Query
- **Animations**: Framer Motion
- **Icons**: Lucide React
- **Notifications**: React Hot Toast

## 📦 Installation

1. **Install dependencies:**

```bash
npm install
# or
yarn install
```

2. **Set up environment variables:**

```bash
cp .env.example .env.local
```

Add your backend API URL:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. **Run the development server:**

```bash
npm run dev
# or
yarn dev
```

4. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## 🏗️ Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── ChatInterface.tsx    # Main chat container
│   ├── MessageBubble.tsx    # Individual message display
│   ├── ChatInput.tsx        # Message input component
│   ├── ChatHeader.tsx       # Chat header with status
│   ├── QuickReplies.tsx     # Quick response buttons
│   └── TypingIndicator.tsx  # Typing animation
├── hooks/              # Custom React hooks
│   └── useChat.ts          # Chat-related API calls
├── lib/               # Utilities and configurations
│   ├── api.ts             # API client setup
│   └── utils.ts           # Helper functions
├── store/             # State management
│   └── chatStore.ts       # Chat state with Zustand
└── types/             # TypeScript definitions
    └── index.ts           # Shared type definitions
```

## 🎨 Key Components

### ChatInterface

The main chat container that orchestrates all chat functionality:

- Message rendering with animations
- Auto-scroll to latest messages
- Connection status monitoring
- Real-time updates

### MessageBubble

Individual message component featuring:

- Sender-specific styling
- Timestamp display
- Intent and confidence indicators
- Action buttons for interactive responses

### ChatInput

Advanced input component with:

- Multi-line support
- Send button with loading states
- Keyboard shortcuts (Enter to send)
- File attachment support (UI ready)
- Voice input placeholder

## 🔌 API Integration

The app integrates with the HR Buddy backend through:

- **Chat Endpoint**: `/api/v1/chat` - Send messages and receive AI responses
- **Leave Balance**: `/api/v1/leave-balance` - Fetch employee leave information
- **Apply Leave**: `/api/v1/apply-leave` - Submit leave applications
- **Holidays**: `/api/v1/holidays` - Get company holiday calendar
- **Health Check**: `/api/v1/health` - Monitor backend connectivity

## 🎯 Features in Detail

### Smart Conversations

- Intent classification with confidence scores
- Context-aware responses
- Action-triggered follow-ups

### Real-time Experience

- Typing indicators
- Optimistic updates
- Connection status monitoring
- Error handling with retries

### Modern UI/UX

- Smooth animations and micro-interactions
- Responsive design for all screen sizes
- Accessibility-focused components
- Toast notifications for feedback

## 🚀 Deployment

### Build for production:

```bash
npm run build
npm start
```

### Deploy to Vercel:

```bash
npm install -g vercel
vercel
```

### Environment Variables for Production:

```env
NEXT_PUBLIC_API_URL=https://your-backend-api.com
```

## 🧪 Development

### Type checking:

```bash
npm run type-check
```

### Linting:

```bash
npm run lint
```

## 📱 Mobile Experience

The app is fully responsive and provides an excellent mobile experience:

- Touch-optimized interface
- Swipe gestures support
- Mobile keyboard handling
- Optimized for various screen sizes

Built with ❤️ for modern HR teams.
