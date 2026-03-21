import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Trash2, Calendar, Mail, Clock, User, LogOut, Scissors, Plus, Save, X, Edit2, ToggleLeft, ToggleRight, History, Filter } from 'lucide-react';

export default function Admin() {
    const [appointments, setAppointments] = useState([]);
    const [services, setServices] = useState([]);
    const [newService, setNewService] = useState({ name: '', duration_minutes: 30, price: 0 });
    const [editingServiceId, setEditingServiceId] = useState(null);
    const [editFormData, setEditFormData] = useState({ name: '', duration_minutes: 0, price: 0 });
    const [showHistory, setShowHistory] = useState(false); 
    const navigate = useNavigate();

    useEffect(() => {
        const isAdmin = localStorage.getItem('isAdmin');
        if (!isAdmin) {
            navigate('/login');
        } else {
            fetchData();
        }
    }, [navigate, showHistory]);

    const fetchData = async () => {
        try {
            const resApps = await fetch(`http://127.0.0.1:8000/api/v1/chat/appointments?show_history=${showHistory}`);
            const dataApps = await resApps.json();
            setAppointments(dataApps);

            const resServices = await fetch('http://127.0.0.1:8000/api/v1/chat/services_all');
            const dataServices = await resServices.json();
            setServices(dataServices);
        } catch (error) {
            console.error("Greška:", error);
        }
    };

    const deleteAppointment = async (id) => {
        if(!confirm("Obrisati ovaj termin?")) return;
        try {
            await fetch(`http://127.0.0.1:8000/api/v1/chat/appointments/${id}`, { method: 'DELETE' });
            fetchData();
        } catch (error) { console.error(error); }
    };

    const addService = async (e) => {
        e.preventDefault();
        try {
            const res = await fetch('http://127.0.0.1:8000/api/v1/chat/services', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(newService)
            });
            if (res.ok) {
                setNewService({ name: '', duration_minutes: 30, price: 0 });
                fetchData(); 
            }
        } catch (error) { console.error(error); }
    };

    const toggleService = async (id) => {
        try {
            await fetch(`http://127.0.0.1:8000/api/v1/chat/services/${id}/toggle`, { method: 'PATCH' });
            setServices(services.map(s => s.id === id ? { ...s, is_active: !s.is_active } : s));
        } catch (error) { console.error(error); }
    };

    const startEditing = (service) => {
        setEditingServiceId(service.id);
        setEditFormData({ name: service.name, duration_minutes: service.duration_minutes, price: service.price });
    };

    const saveService = async (id) => {
        try {
            await fetch(`http://127.0.0.1:8000/api/v1/chat/services/${id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(editFormData)
            });
            setEditingServiceId(null);
            fetchData();
        } catch (error) { console.error(error); }
    };

    const handleLogout = () => {
        localStorage.removeItem('isAdmin');
        localStorage.removeItem('adminEmail');
        navigate('/login');
    };

    const isPast = (dateString) => {
        return new Date(dateString) < new Date();
    };

    return (
        <div className="min-h-screen bg-gray-100 p-8">
            <div className="max-w-7xl mx-auto space-y-12">
                
                <div className="flex justify-between items-center">
                    <h1 className="text-3xl font-bold text-gray-800">⚙️ Admin Panel</h1>
                    <button onClick={handleLogout} className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700 flex items-center gap-2 shadow">
                        <LogOut size={16} /> Odjava
                    </button>
                </div>

                <div className="bg-white rounded-xl shadow-lg p-6">
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-xl font-bold text-gray-700 flex items-center gap-2">
                            <Scissors className="text-blue-600" /> Katalog Usluga & Cjenik
                        </h2>
                    </div>

                    <form onSubmit={addService} className="flex gap-4 mb-8 bg-blue-50 p-4 rounded-lg items-end">
                        <div className="flex-1">
                            <label className="text-xs font-bold text-gray-500 uppercase">Naziv Usluge</label>
                            <input required type="text" placeholder="npr. Feniranje" className="w-full p-2 border rounded" 
                                value={newService.name} onChange={e => setNewService({...newService, name: e.target.value})} />
                        </div>
                        <div className="w-32">
                            <label className="text-xs font-bold text-gray-500 uppercase">Trajanje (min)</label>
                            <input required type="number" className="w-full p-2 border rounded" 
                                value={newService.duration_minutes} onChange={e => setNewService({...newService, duration_minutes: parseInt(e.target.value)})} />
                        </div>
                        <div className="w-32">
                            <label className="text-xs font-bold text-gray-500 uppercase">Cijena (KM)</label>
                            <input required type="number" step="0.5" className="w-full p-2 border rounded" 
                                value={newService.price} onChange={e => setNewService({...newService, price: parseFloat(e.target.value)})} />
                        </div>
                        <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 flex items-center gap-2 h-10">
                            <Plus size={18} /> Dodaj
                        </button>
                    </form>

                    <table className="w-full text-left border-collapse">
                        <thead className="bg-gray-50 border-b">
                            <tr>
                                <th className="p-3 text-gray-600">ID</th>
                                <th className="p-3 text-gray-600">Naziv</th>
                                <th className="p-3 text-gray-600">Trajanje</th>
                                <th className="p-3 text-gray-600">Cijena</th>
                                <th className="p-3 text-right">Status / Akcije</th>
                            </tr>
                        </thead>
                        <tbody>
                            {services.map(s => (
                                <tr key={s.id} className={`border-b hover:bg-gray-50 ${!s.is_active ? 'opacity-50' : ''}`}>
                                    <td className="p-3 text-gray-500">#{s.id}</td>
                                    
                                    {editingServiceId === s.id ? (
                                        <>
                                            <td className="p-3"><input className="border p-1 rounded w-full" value={editFormData.name} onChange={e => setEditFormData({...editFormData, name: e.target.value})} /></td>
                                            <td className="p-3"><input type="number" className="border p-1 rounded w-20" value={editFormData.duration_minutes} onChange={e => setEditFormData({...editFormData, duration_minutes: e.target.value})} /> min</td>
                                            <td className="p-3"><input type="number" step="0.5" className="border p-1 rounded w-20" value={editFormData.price} onChange={e => setEditFormData({...editFormData, price: e.target.value})} /> KM</td>
                                            <td className="p-3 text-right flex justify-end gap-2">
                                                <button onClick={() => saveService(s.id)} className="text-green-600 bg-green-100 p-2 rounded"><Save size={16} /></button>
                                                <button onClick={() => setEditingServiceId(null)} className="text-gray-600 bg-gray-100 p-2 rounded"><X size={16} /></button>
                                            </td>
                                        </>
                                    ) : (
                                        <>
                                            <td className="p-3 font-medium">{s.name}</td>
                                            <td className="p-3">{s.duration_minutes} min</td>
                                            <td className="p-3 font-bold text-green-700">{s.price} KM</td>
                                            <td className="p-3 text-right flex justify-end gap-2 items-center">
                                                <button 
                                                    onClick={() => toggleService(s.id)} 
                                                    className={`p-2 rounded flex items-center gap-1 text-sm font-bold ${s.is_active ? 'text-green-600 bg-green-50' : 'text-gray-500 bg-gray-100'}`}
                                                >
                                                    {s.is_active ? <ToggleRight size={24} /> : <ToggleLeft size={24} />}
                                                    {s.is_active ? "AKTIVNO" : "NEAKTIVNO"}
                                                </button>
                                                <button onClick={() => startEditing(s)} className="text-blue-500 hover:bg-blue-50 p-2 rounded"><Edit2 size={16} /></button>
                                            </td>
                                        </>
                                    )}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>

                <div className="bg-white rounded-xl shadow-lg p-6">
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-xl font-bold text-gray-700 flex items-center gap-2">
                            <Calendar className="text-purple-600" /> 
                            {showHistory ? "Sve Rezervacije (Arhiva)" : "Nadolazeće Rezervacije"}
                        </h2>
                        
                        <button 
                            onClick={() => setShowHistory(!showHistory)}
                            className={`flex items-center gap-2 px-4 py-2 rounded shadow transition ${showHistory ? 'bg-purple-600 text-white' : 'bg-white text-gray-600 border'}`}
                        >
                            {showHistory ? <Filter size={16}/> : <History size={16} />}
                            {showHistory ? "Prikaži samo buduće" : "Prikaži povijest"}
                        </button>
                    </div>

                    <table className="w-full text-left border-collapse">
                        <thead className="bg-gray-50 border-b border-gray-200">
                            <tr>
                                <th className="p-4 font-semibold text-gray-600 w-16">ID</th>
                                <th className="p-4 font-semibold text-gray-600">Usluga</th>
                                <th className="p-4 font-semibold text-gray-600">Klijent</th>
                                <th className="p-4 font-semibold text-gray-600">Email</th>
                                <th className="p-4 font-semibold text-gray-600">Datum</th>
                                <th className="p-4 font-semibold text-gray-600">Status</th>
                                <th className="p-4 text-right">Akcije</th>
                            </tr>
                        </thead>
                        <tbody>
                            {appointments.length === 0 ? (
                                <tr>
                                    <td colSpan="7" className="p-8 text-center text-gray-500 italic">
                                        Nema {showHistory ? '' : 'budućih'} rezervacija.
                                    </td>
                                </tr>
                            ) : appointments.map((app) => (
                                <tr key={app.id} className={`border-b hover:bg-gray-50 transition ${isPast(app.start_time) ? 'bg-gray-50 opacity-70' : ''}`}>
                                    <td className="p-4 text-gray-500">#{app.id}</td>
                                    <td className="p-4 font-semibold text-purple-700">
                                        {app.service ? app.service.name : <span className="text-gray-400">N/A</span>}
                                    </td>
                                    <td className="p-4 font-medium">{app.guest_name || "Nepoznato"}</td>
                                    <td className="p-4 text-blue-600">{app.guest_email || "-"}</td>
                                    <td className="p-4">
                                        <div className="flex flex-col">
                                            <span className="font-medium">{new Date(app.start_time).toLocaleDateString('hr-HR')}</span>
                                            <span className="text-sm text-gray-500">{new Date(app.start_time).toLocaleTimeString('hr-HR', {hour:'2-digit', minute:'2-digit'})}</span>
                                        </div>
                                    </td>
                                    <td className="p-4">
                                        {isPast(app.start_time) ? (
                                            <span className="bg-gray-200 text-gray-600 px-2 py-1 rounded-full text-xs font-bold">ZAVRŠENO</span>
                                        ) : (
                                            <span className="bg-green-100 text-green-700 px-2 py-1 rounded-full text-xs font-bold">AKTIVNO</span>
                                        )}
                                    </td>
                                    <td className="p-4 text-right">
                                        {isPast(app.start_time) ? (
                                            <button disabled className="text-gray-300 p-2 cursor-not-allowed" title="Završen termin se ne može brisati">
                                                <Trash2 size={18} />
                                            </button>
                                        ) : (
                                            <button onClick={() => deleteAppointment(app.id)} className="text-red-500 hover:bg-red-50 p-2 rounded" title="Otkaži termin">
                                                <Trash2 size={18} />
                                            </button>
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>

            </div>
        </div>
    );
}