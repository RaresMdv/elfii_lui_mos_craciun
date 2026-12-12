import { Navigate, Route, Routes } from 'react-router-dom';
import Header from './components/Header.jsx';
import ProtectedRoute from './components/ProtectedRoute.jsx';
import Spinner from './components/Spinner.jsx';
import { useAuth } from './context/AuthContext.jsx';
import Home from './pages/Home.jsx';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Profile from './pages/Profile.jsx';
import Crud from './pages/Crud.jsx';
import FindLetter from './pages/FindLetter.jsx';
import Events from './pages/Events.jsx';
import EventDetail from './pages/EventDetail.jsx';

export default function App() {
  const { loading } = useAuth();
  if (loading) return <Spinner label="Se verifică sesiunea…" />;

  return (
    <>
      <Header />
      <main className="page">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/events" element={<Events />} />
          <Route path="/events/:eventId" element={<EventDetail />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/profile/:profileId"
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />
          <Route
            path="/crud"
            element={
              <ProtectedRoute roles={['superadmin', 'moderator']}>
                <Crud />
              </ProtectedRoute>
            }
          />
          <Route
            path="/find-letter"
            element={
              <ProtectedRoute roles={['receptioner']}>
                <FindLetter />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  );
}
