
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";
import "./MyProfile.css";

function MyProfile() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchProfile() {
      try {
        const data = await apiRequest("/auth/me");
        setProfile(data.user);
      } catch (err) {
        setError(err.message || "Unable to load profile");
      } finally {
        setLoading(false);
      }
    }

    fetchProfile();
  }, []);

  if (loading) return <p>Loading profile...</p>;
  if (error) return <p className="error-message">{error}</p>;
  if (!profile) return <p>Profile not found.</p>;

  return (
    <div className="profile-container">
    <h2>My Profile</h2>

    <div className="profile-card">
      <div className="profile-top">
        <div className="profile-avatar">
          {profile.name?.charAt(0).toUpperCase() || "S"}
        </div>

        <div>
          <h3>{profile.name}</h3>
          <p className="profile-email">{profile.email}</p>
        </div>
      </div>

      <div className="profile-information">
        <h3>Personal Information</h3>

        <div className="profile-details">
          <div className="profile-detail">
            <span>Full Name</span>
            <strong>{profile.name}</strong>
          </div>

          <div className="profile-detail">
            <span>Email Address</span>
            <strong>{profile.email}</strong>
          </div>

          <div className="profile-detail">
            <span>Student ID</span>
            <strong>{profile._id}</strong>
          </div>
        </div>
      </div>
    </div>
  </div>
  );
}

export default MyProfile;
