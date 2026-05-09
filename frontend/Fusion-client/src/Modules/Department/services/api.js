/**
 * services/api.js — Department Module
 * Centralized API communication layer.
 * All backend calls live here. No component imports axios or fetch directly.
 */

import axios from "axios";
import { host } from "../../../routes/globalRoutes";

export { host };

// ── Auth helper ────────────────────────────────────────────────────────────────
const getAuthHeaders = () => ({
  Authorization: `Token ${localStorage.getItem("authToken")}`,
});

const getAuthJsonHeaders = () => ({
  ...getAuthHeaders(),
  "Content-Type": "application/json",
});

// ── User / Department ──────────────────────────────────────────────────────────
export const fetchUserDepartment = () =>
  axios.get(`${host}/dep/api/dep-main/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

// ── Announcements ──────────────────────────────────────────────────────────────
export const fetchAnnouncementsByBranch = (branch) =>
  axios.get(`${host}/dep/api/ann-data/${branch}/?t=${new Date().getTime()}`, {
    headers: getAuthJsonHeaders(),
  });

export const createAnnouncement = (formData) =>
  axios.post(`${host}/dep/api/announcements/`, formData, {
    headers: getAuthHeaders(),
  });

export const deleteAnnouncement = (id) =>
  axios.delete(`${host}/dep/api/announcements/${id}/remove/`, {
    headers: getAuthHeaders(),
  });

// ── Faculty ───────────────────────────────────────────────────────────────────
export const fetchFacultyByBranch = (branch) =>
  axios.get(`${host}/dep/api/faculty-data/${branch}/?t=${new Date().getTime()}`, {
    headers: getAuthJsonHeaders(),
  });

// ── Students ──────────────────────────────────────────────────────────────────
export const fetchStudentsByBid = (bid) =>
  axios.get(`${host}/dep/api/all-students/${bid}/`, {
    headers: getAuthJsonHeaders(),
  });

// ── Labs ──────────────────────────────────────────────────────────────────────
export const fetchLabs = () =>
  axios.get(`${host}/dep/api/labs/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const createLab = (labData) =>
  axios.post(`${host}/dep/api/labsadd/`, labData, {
    headers: getAuthHeaders(),
  });

export const deleteLabs = (labIds) =>
  axios.delete(`${host}/dep/api/labs/delete/`, {
    headers: getAuthHeaders(),
    data: { lab_ids: labIds },
  });

// ── Facilities ────────────────────────────────────────────────────────────────
export const fetchFacilities = () =>
  axios.get(`${host}/dep/api/facilities/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const createFacility = (formData) =>
  axios.post(`${host}/dep/api/facilities/`, formData, {
    headers: {
      ...getAuthHeaders(),
      "Content-Type": "multipart/form-data",
    },
  });

export const deleteFacilities = (facilityIds) =>
  axios.delete(`${host}/dep/api/facilities/delete/`, {
    headers: getAuthHeaders(),
    data: { facility_ids: facilityIds },
  });

// ── Department Information ────────────────────────────────────────────────────
export const fetchDepartmentInfo = () =>
  axios.get(`${host}/dep/api/information/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const updateDepartmentInfo = (data) =>
  axios.put(`${host}/dep/api/information/update-create/`, data, {
    headers: getAuthHeaders(),
  });

export const submitDeptChangeRequest = (payload) =>
  axios.post(`${host}/dep/api/department-changes/create/`, payload, {
    headers: getAuthJsonHeaders(),
  });

// ── Feedback ──────────────────────────────────────────────────────────────────
export const fetchFeedback = () =>
  axios.get(`${host}/dep/api/feedback/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const submitFeedback = (feedbackData) =>
  axios.post(`${host}/dep/api/feedback/create/`, feedbackData, {
    headers: getAuthJsonHeaders(),
  });

// ── Stock Items and Requests ───────────────────────────────────────────────────
export const fetchStockItems = () =>
  axios.get(`${host}/dep/api/stock-items/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const fetchStockRequests = () =>
  axios.get(`${host}/dep/api/stock-requests/?t=${new Date().getTime()}`, { headers: getAuthHeaders() });

export const createStockRequest = (requestData) =>
  axios.post(`${host}/dep/api/stock-requests/`, requestData, {
    headers: getAuthJsonHeaders(),
  });

export const approveStockRequest = (id) =>
  axios.post(`${host}/dep/api/stock-requests/${id}/approve/`, {}, {
    headers: getAuthHeaders(),
  });

export const rejectStockRequest = (id) =>
  axios.post(`${host}/dep/api/stock-requests/${id}/reject/`, {}, {
    headers: getAuthHeaders(),
  });

export const issueStockRequest = (id) =>
  axios.post(`${host}/dep/api/stock-requests/${id}/issue/`, {}, {
    headers: getAuthHeaders(),
  });

export const resolveFeedback = (id) =>
  axios.post(`${host}/dep/api/feedback/${id}/resolve/`, {}, {
    headers: getAuthHeaders(),
  });

// ── My Issued Stock (Faculty lab view) ────────────────────────────────────────
export const fetchMyIssuedStock = (branch = "") => {
  const url = branch
    ? `${host}/dep/api/stock-requests/my-issued/?dept=${branch}&t=${new Date().getTime()}`
    : `${host}/dep/api/stock-requests/my-issued/?t=${new Date().getTime()}`;
  return axios.get(url, { headers: getAuthHeaders() });
};

// ── Timetable ─────────────────────────────────────────────────────────────────
export const fetchTimetable = (branch = "") => {
  const url = branch 
    ? `${host}/dep/api/timetable/?branch=${branch}&t=${new Date().getTime()}`
    : `${host}/dep/api/timetable/?t=${new Date().getTime()}`;
  return axios.get(url, { headers: getAuthHeaders() });
};

export const submitTimetable = (data) =>
  axios.post(`${host}/dep/api/timetable/`, data, {
    headers: getAuthJsonHeaders(),
  });

export const deleteTimetable = (id) =>
  axios.delete(`${host}/dep/api/timetable/${id}/`, {
    headers: getAuthHeaders(),
  });