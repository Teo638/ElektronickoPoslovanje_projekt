import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { GoogleOAuthProvider } from '@react-oauth/google'; 
import './index.css'
import App from './App.jsx'
import Admin from './Admin.jsx'
import Login from './Login.jsx' 


const GOOGLE_CLIENT_ID = "519219598074-c3ei18jfm4tavb6ad28sg3jorih7mt0v.apps.googleusercontent.com"; 

console.log("Moj Client ID je:", GOOGLE_CLIENT_ID); 

createRoot(document.getElementById('root')).render(
  <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}> 
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="/login" element={<Login />} /> 
      </Routes>
    </BrowserRouter>
  </GoogleOAuthProvider>
)