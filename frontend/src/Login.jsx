import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GoogleLogin } from '@react-oauth/google'; 
import { Lock } from 'lucide-react';

export default function Login() {
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleGoogleSuccess = async (credentialResponse) => {
        try {
            console.log("Google Token dobiven, šaljem na backend...");
            
            
            const res = await fetch('http://127.0.0.1:8000/api/v1/auth/google-login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ token: credentialResponse.credential }),
            });

            const data = await res.json();

            if (res.ok) {
                console.log("Backend potvrdio: Admin je!");
                
                localStorage.setItem('isAdmin', 'true');
                localStorage.setItem('adminEmail', data.user.email);
                navigate('/admin');
            } else {
                
                setError(data.detail || "Prijava nije uspjela.");
            }
        } catch (err) {
            setError("Greška pri spajanju na server.");
            console.error(err);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-gray-100">
            <div className="bg-white p-8 rounded-xl shadow-lg w-full max-w-sm text-center">
                <div className="flex justify-center mb-4">
                    <div className="bg-blue-100 p-3 rounded-full">
                        <Lock className="w-6 h-6 text-blue-600" />
                    </div>
                </div>
                <h2 className="text-2xl font-bold mb-2 text-gray-800">Admin Prijava</h2>
                <p className="text-gray-500 mb-6 text-sm">
                    Prijavite se službenim Google računom za pristup.
                </p>
                
                <div className="flex justify-center">
                    <GoogleLogin
                        onSuccess={handleGoogleSuccess}
                        onError={() => setError('Google prijava nije uspjela.')}
                        theme="filled_blue"
                        shape="pill"
                        text="signin_with"
                    />
                </div>

                {error && (
                    <div className="mt-4 p-3 bg-red-50 text-red-600 text-sm rounded border border-red-200">
                        {error}
                    </div>
                )}
                
                <div className="mt-6 text-xs text-gray-400">
                    Samo za ovlašteno osoblje.
                </div>
            </div>
        </div>
    );
}