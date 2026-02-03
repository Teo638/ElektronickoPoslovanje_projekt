import React, { useState, useEffect, useRef } from 'react';
import { Send, User, Bot, Calendar, Loader2 } from 'lucide-react';

const WEBSOCKET_URL = "ws://127.0.0.1:8000/api/v1/chat/ws";

function App() {
  const [name, setName] = useState('');
  const [messages, setMessages] = useState([
    { role: 'bot', text: 'Učitavam cjenik...' } 
  ]);
  const [input, setInput] = useState('');
  const [email, setEmail] = useState(''); 
  const [isConnected, setIsConnected] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  
  const ws = useRef(null);
  const messagesEndRef = useRef(null);


  useEffect(() => {
    const fetchServicesAndGreet = async () => {
        try {
            const res = await fetch('http://127.0.0.1:8000/api/v1/chat/services_list');
            const services = await res.json();
            
            if (services.length > 0) {
                
                const serviceList = services.map(s => `• ${s.name}: ${s.price}KM`).join('<br/>');
                
                const greeting = `Pozdrav! Ja sam vaš AI asistent.<br/><br/><b>Naše usluge:</b><br/>${serviceList}<br/><br/>Kako vam mogu pomoći oko termina?`;
                
                setMessages([{ role: 'bot', text: greeting }]);
            } else {
                setMessages([{ role: 'bot', text: 'Pozdrav! Ja sam vaš AI asistent. Kako vam mogu pomoći oko termina?' }]);
            }
        } catch (error) {
            console.error("Greška kod dohvata usluga:", error);
            setMessages([{ role: 'bot', text: 'Pozdrav! Sustav se pokreće...' }]);
        }
    };

    fetchServicesAndGreet();
  }, []);
  

  useEffect(() => {
    ws.current = new WebSocket(WEBSOCKET_URL);

    ws.current.onopen = () => {
      console.log("WebSocket Connected");
      setIsConnected(true);
    };

    ws.current.onclose = () => {
      console.log("WebSocket Disconnected");
      setIsConnected(false);
    };

    ws.current.onmessage = (event) => {
      setIsTyping(false);
      const botMessage = { role: 'bot', text: event.data };
      setMessages((prev) => [...prev, botMessage]);
    };

    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const sendMessage = () => {
    if (!input.trim()) return;

    const userMessage = { role: 'user', text: input };
    setMessages((prev) => [...prev, userMessage]);
    setIsTyping(true);

    const payload = JSON.stringify({
      message: input,
      email: email,
      name: name
    });

    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(payload);
    } else {
      console.error("WebSocket nije spojen.");
      setMessages((prev) => [...prev, { role: 'bot', text: ' Greška: Veza sa serverom je prekinuta.' }]);
      setIsTyping(false);
    }

    setInput('');
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') sendMessage();
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-100 p-4">
      
      <div className="w-full max-w-md bg-white rounded-2xl shadow-xl overflow-hidden flex flex-col h-[80vh]">
        
        <div className="bg-blue-600 p-4 text-white flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="bg-white/20 p-2 rounded-full">
              <Calendar className="w-6 h-6" />
            </div>
            <div>
              <h1 className="font-bold text-lg">Salon AI Asistent</h1>
              <div className="flex items-center gap-1 text-xs opacity-90">
                <span className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400' : 'bg-red-400'}`}></span>
                {isConnected ? 'Online' : 'Connecting...'}
              </div>
            </div>
          </div>
        </div>

        <div className="bg-gray-50 p-3 border-b border-gray-200 flex flex-col gap-2">
           <input 
              type="text" 
              placeholder="Vaše ime..." 
              className="w-full text-sm p-2 border border-gray-300 rounded focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              value={name}
              onChange={(e) => setName(e.target.value)}
           />
           <input 
              type="email" 
              placeholder="Vaš e-mail za potvrdu..." 
              className="w-full text-sm p-2 border border-gray-300 rounded focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
           />
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
          {messages.map((msg, index) => (
            <div key={index} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`flex items-end gap-2 max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                
                <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${msg.role === 'user' ? 'bg-blue-600' : 'bg-green-600'}`}>
                  {msg.role === 'user' ? <User className="w-5 h-5 text-white" /> : <Bot className="w-5 h-5 text-white" />}
                </div>

                <div className={`p-3 rounded-2xl text-sm ${
                  msg.role === 'user' 
                    ? 'bg-blue-600 text-white rounded-br-none' 
                    : 'bg-white border border-gray-200 text-gray-800 rounded-bl-none shadow-sm'
                }`}>
                  
                  <span dangerouslySetInnerHTML={{ 
                        __html: msg.text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" class="underline font-bold text-blue-600 bg-blue-50 px-1 rounded">Dodaj u kalendar</a>') 
                     }} />
                </div>
              </div>
            </div>
          ))}

          {isTyping && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 p-3 rounded-2xl rounded-bl-none shadow-sm flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin text-gray-400" />
                <span className="text-xs text-gray-400">AI provjerava termin...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-4 bg-white border-t border-gray-200">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Napišite poruku (npr. 'Šišanje sutra u 16h')..."
              className="flex-1 p-3 border border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
              disabled={!isConnected}
            />
            <button 
              onClick={sendMessage}
              disabled={!isConnected || !input.trim()}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white p-3 rounded-full transition-colors shadow-lg"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}

export default App;