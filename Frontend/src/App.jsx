import "./App.css";
import { useEffect, useState } from "react";
import { Routes, Route } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Applications from "./pages/Applications";
import Navbar from "./components/Navbar";
import ApplicationDetails from "./pages/ApplicationDetails";
import {
  getApplications,
  createApplication,
  updateApplication,
  deleteApplication,
} from "./api/applications";

function parseSalary(salary) {
  return Number(String(salary ?? "").replace(/[^0-9.-]/g, "")) || 0;
}

function prepareApplicationData(data) {
  return {
    ...data,
    date_applied: data.date_applied || null,
    interview_date: data.interview_date || null,
  };
}

function App() {
  const [applications, setApplications] = useState([]);

  const [formData, setFormData] = useState({
    company: "",
    job_title: "",
    status: "applied",
    salary: "",
    location: "",
    date_applied: "",
    interview_date: "",
    follow_up_date: "",
    follow_up_completed: false,
    job_link: "",
    notes: "",
  });

  const [editFormData, setEditFormData] = useState({
    company: "",
    job_title: "",
    status: "applied",
    salary: "",
    location: "",
    date_applied: "",
    interview_date: "",
    follow_up_date: "",
    follow_up_completed: false,
    job_link: "",
    notes: "",
  });

  const [editingApplication, setEditingApplication] = useState(null);

  const [searchTerm, setSearchTerm] = useState("");

  const [statusFilter, setStatusFilter] = useState("all");

  const [sortOption, setSortOption] = useState("newest");

  const [error, setError] = useState("");

  const filteredApplications = applications.filter((application) => {
    const normalizedSearch = searchTerm.toLowerCase();

    const matchesSearch =
      (application.company ?? "").toLowerCase().includes(normalizedSearch) ||
      (application.job_title ?? "").toLowerCase().includes(normalizedSearch) ||
      (application.location ?? "").toLowerCase().includes(normalizedSearch);

    const matchesStatus =
      statusFilter === "all" || application.status === statusFilter;

    return matchesSearch && matchesStatus;
  });

  const sortedApplications = [...filteredApplications].sort((a, b) => {
    if (sortOption === "newest") {
      return new Date(b.date_applied) - new Date(a.date_applied);
    }

    if (sortOption === "oldest") {
      return new Date(a.date_applied) - new Date(b.date_applied);
    }

    if (sortOption === "company") {
      return a.company.localeCompare(b.company);
    }

    if (sortOption === "salary") {
      return parseSalary(b.salary) - parseSalary(a.salary);
    }

    return 0;
  });

  useEffect(() => {
    getApplications()
      .then((data) => {
        setApplications(data);
        setError("");
      })
      .catch(() => {
        setError(
          "Could not load applications. Make sure the backend is running.",
        );
      });
  }, []);

  function handleChange(event) {
    setFormData({
      ...formData,
      [event.target.name]: event.target.value,
    });
  }

  function handleEditChange(event) {
    setEditFormData({
      ...editFormData,
      [event.target.name]: event.target.value,
    });
  }

  function handleSubmit(event) {
    event.preventDefault();
    setError("");

    createApplication(prepareApplicationData(formData))
      .then((newApplication) => {
        setApplications((currentApplications) => [
          ...currentApplications,
          newApplication,
        ]);

        setFormData({
          company: "",
          job_title: "",
          status: "applied",
          salary: "",
          location: "",
          date_applied: "",
          interview_date: "",
          follow_up_date: "",
          follow_up_completed: false,
          job_link: "",
          notes: "",
        });
      })
      .catch(() => {
        setError("Could not add the application :(. Please try again");
      });
  }

  function handleDelete(id) {
    setError("");

    deleteApplication(id)
      .then(() => {
        setApplications((currentApplications) =>
          currentApplications.filter((application) => application.id !== id),
        );
      })
      .catch(() => {
        setError("Could not delete the application :(. Please try again.");
      });
  }

  function handleEditClick(application) {
    setEditingApplication(application);

    setEditFormData({
      company: application.company,
      job_title: application.job_title,
      status: application.status,
      salary: application.salary,
      location: application.location,
      date_applied: application.date_applied ?? "",
      interview_date: application.interview_date || "",
      follow_up_date: application.follow_up_date || "",
      follow_up_completed: application.follow_up_completed ?? false,
      job_link: application.job_link,
      notes: application.notes,
    });
  }

  function handleEditSubmit(event) {
    event.preventDefault();
    setError("");

    updateApplication(
      editingApplication.id,
      prepareApplicationData(editFormData),
    )
      .then((updatedApplication) => {
        setApplications((currentApplications) =>
          currentApplications.map((application) =>
            application.id === updatedApplication.id
              ? updatedApplication
              : application,
          ),
        );
        setEditingApplication(null);
      })
      .catch(() => {
        setError("Could not update the application :(. Please try again.");
      });
  }

  function handleStatusUpdate(id, newStatus, application) {
    setError("");

    const updatedApplication = {
      ...application,
      status: newStatus,
    };

    updateApplication(id, updatedApplication)
      .then((updatedData) => {
        setApplications((currentApplications) =>
          currentApplications.map((app) => (app.id === id ? updatedData : app)),
        );
      })
      .catch(() => {
        setError(
          "Could not update the application status :(. Please try again.",
        );
      });
  }

  return (
    <div className="container">
      <Navbar />

      {error && <p className="error-message">{error}</p>}

      <Routes>
        <Route path="/" element={<Dashboard applications={applications} />} />
        <Route
          path="/dashboard"
          element={<Dashboard applications={applications} />}
        />
        <Route
          path="/applications"
          element={
            <Applications
              applications={sortedApplications}
              handleStatusUpdate={handleStatusUpdate}
              handleEditClick={handleEditClick}
              handleDelete={handleDelete}
              editingApplication={editingApplication}
              editFormData={editFormData}
              handleEditChange={handleEditChange}
              handleEditSubmit={handleEditSubmit}
              setEditingApplication={setEditingApplication}
              formData={formData}
              handleChange={handleChange}
              handleSubmit={handleSubmit}
              searchTerm={searchTerm}
              setSearchTerm={setSearchTerm}
              statusFilter={statusFilter}
              setStatusFilter={setStatusFilter}
              sortOption={sortOption}
              setSortOption={setSortOption}
              setEditFormData={setEditFormData}
            />
          }
        />
        <Route path="/applications/:id" element={<ApplicationDetails />} />
      </Routes>
    </div>
  );
}

export default App;
