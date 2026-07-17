# 🎨 Maya - Visual Guide & Screenshots Reference

> This document describes the visual layout and user interface of the Maya application.

---

## 📱 Login Page

```
┌─────────────────────────────────────────┐
│                                         │
│        🤖 Maya                          │
│   AI Chat with RAG & Multi-Provider    │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │ ⌚ Login  ↔️  Register           │   │
│  └─────────────────────────────────┘   │
│                                         │
│  Username: [________________]           │
│                                         │
│  Email:    [________________]           │
│                                         │
│  Password: [________________]           │
│                                         │
│  [    Login Button    ]                 │
│                                         │
│  Don't have account? Register here      │
│                                         │
└─────────────────────────────────────────┘

Features:
✨ Smooth gradient background
✨ Tab switching (Login/Register)
✨ Form validation
✨ Error messages
✨ Framer Motion transitions
```

---

## 💬 Chat Page

```
┌──────────────────────────────────────────────────────┐
│  🤖 Maya AI Chat                                  🔴 │
│  Connected                                           │
├──────────────────────────────────────────────────────┤
│  Sidebar │ Messages Area           │  Config Panel   │
│          │                         │                 │
│ + New    │ [AI] Based on your... │ LLM: openai    │
│ ⚙️ Config│                       │ Model: gpt-4   │
│ 📊 Stats │ [User] What's here?   │                 │
│ 📚 RAG   │                       │ Status: ✓       │
│ ⏚ Logout │ [AI] I found...       │                 │
│          │                       │ Files: 3       │
│          │ [User] Tell me more   │ Chunks: 95     │
│          │                       │                 │
│          │ ⏳ Typing...          │                 │
│          │                       │ [Type msg...]   │
│          │                       │ [Send Button]   │
└──────────────────────────────────────────────────────┘

Features:
✨ Real-time message streaming
✨ User/AI message avatars (React Icons)
✨ Message fade-in animations (Framer Motion)
✨ Connection status indicator (🔴 green when connected)
✨ Typing animation (⏳)
✨ Responsive layout
```

---

## 📊 Analytics Dashboard

```
┌──────────────────────────────────────────────────────┐
│  📊 Analytics Dashboard                              │
│                              [Back] [Settings] [X]   │
├──────────────────────────────────────────────────────┤
│                                                      │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐ │
│  │💬 Chat      │  │📁 Files     │  │🤖 Providers  │ │
│  │             │  │             │  │              │ │
│  │Messages: 42 │  │Files: 3     │  │Used: 2       │ │
│  │Tokens: 8532 │  │Chunks: 95   │  │Top: GPT-4    │ │
│  │Avg Lat: 234ms│  │Avg Time: 3s │  │              │ │
│  └─────────────┘  └─────────────┘  └──────────────┘ │
│                                                      │
│  Token Breakdown (Recharts)                          │
│  ┌──────────────────────────────────────────────┐   │
│  │ Input Tokens  5,230 ████████████░░░░░░░░ 61% │   │
│  │ Output Tokens 3,302 ███████░░░░░░░░░░░░░  39% │   │
│  │ Total: 8,532                                 │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  Model Usage Chart (Recharts)                        │
│  ┌──────────────────────────────────────────────┐   │
│  │ GPT-4        28 uses    ████████████░░░░   │    │
│  │ GPT-3.5      10 uses    ████░░░░░░░░░░░░   │    │
│  │ Claude       4 uses     ██░░░░░░░░░░░░░░   │    │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  Daily Activity (Line Chart)                         │
│  ┌──────────────────────────────────────────────┐   │
│  │  Messages per day (7-day trend)              │   │
│  │     ╭─                                       │   │
│  │  10 ├  ╭──╮                                  │   │
│  │     │  │  │  ╭─╮ ╭─╮                        │   │
│  │   5 ┤──╯  ╰──╯ ╰─╯  ╭───                    │   │
│  │     │                 │                      │   │
│  │   0 └─────────────────────────────────────   │   │
│  │     Mon Tue Wed Thu Fri Sat Sun             │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
└──────────────────────────────────────────────────────┘

Features:
✨ Beautiful stat cards with icons
✨ Interactive bar & line charts (Recharts)
✨ Responsive grid layout
✨ Real-time data updates
✨ Smooth animations on load (Framer Motion)
✨ Color-coded metrics
```

---

## 🎨 UI Components

### Buttons with Framer Motion
```
┌─────────────────────────────────────────┐
│                                         │
│  Normal State:  [ Send ]                │
│  Hover State:   [ Send ] (scale: 1.05) │
│  Click State:   [ Send ] (scale: 0.95) │
│                                         │
│  Disabled:      [ Send ] (opacity: 0.5)│
│                                         │
└─────────────────────────────────────────┘
```

### Message Bubbles with React Icons
```
┌──────────────────────────────────────┐
│                                      │
│  User Message:                       │
│  [👤] "What's in the document?"  │
│         Right-aligned, blue         │
│                                      │
│  AI Message:                         │
│  [🤖] "Based on your upload..."   │
│       Left-aligned, gray            │
│                                      │
└──────────────────────────────────────┘
```

---

## 🎯 Animation Effects

### Page Transitions (Framer Motion)
- ✨ Fade in: opacity 0 → 1
- ✨ Slide down: y -50px → 0
- ✨ Duration: 0.5 seconds

### Hover Effects (Framer Motion)
- ✨ Scale up: 1.0 → 1.05
- ✨ Smooth transition
- ✨ Visual feedback

### Message Animations
- ✨ Fade in: opacity 0 → 1
- ✨ Slide up: y 10px → 0
- ✨ Duration: 0.3 seconds

---

## 🎨 Color Palette

| Element | Color | Hex |
|---------|-------|-----|
| Primary | Blue | #3b82f6 |
| Secondary | Purple | #8b5cf6 |
| Success | Green | #10b981 |
| Error | Red | #ef4444 |
| Background | White | #ffffff |
| Text | Dark Gray | #1f2937 |

---

## 📦 Libraries Providing Visual Features

| Feature | Library | Version |
|---------|---------|---------|
| Animations | Framer Motion | 10.16.16 |
| Charts | Recharts | 2.10.3 |
| Icons | React Icons | 5.0.1 |
| Advanced FX | GSAP | 3.12.2 |
| Styling | Tailwind CSS | 3.4.1 |

---

## 🚀 To See It Live

```bash
cd frontend
npm install
npm run dev
open http://localhost:3000
```

Register → Configure LLM → Upload file → Start chatting!

---

**Experience the beautiful, animated interface of Maya!** ✨
