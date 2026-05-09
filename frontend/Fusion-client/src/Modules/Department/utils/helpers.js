/**
 * utils/helpers.js — Department Module
 * Reusable pure helper functions.
 * Extracted from components to avoid duplication.
 */

// ── Date formatting ────────────────────────────────────────────────────────────
/**
 * Formats an ISO date string to "Jan. 1, 2024" style.
 * Previously duplicated inline in Announcements.jsx.
 */
export function formatDateWithPeriod(dateString) {
  if (!dateString) return "";
  const date = new Date(dateString);
  if (Number.isNaN(date.getTime())) return dateString;
  const options = { year: "numeric", month: "short", day: "numeric" };
  const formattedDate = date.toLocaleDateString("en-US", options);
  return formattedDate.replace(/(\w+)\s/, "$1. ");
}

// ── Year calculation ──────────────────────────────────────────────────────────
/**
 * Returns the current academic year start.
 * Previously duplicated as global mutable `year` in Studentcat.jsx.
 */
export function getAcademicYear() {
  const now = new Date();
  return now.getMonth() >= 8 ? now.getFullYear() : now.getFullYear() - 1;
}

// ── Programme resolution ──────────────────────────────────────────────────────
/**
 * Resolves a category string (e.g. "btech1") to its programme name.
 * Previously inline in Studentcat.jsx.
 */
export function getProgrammeFromCategory(category) {
  if (!category) return "";
  if (category.startsWith("btech")) return "B.Tech";
  if (category.startsWith("bdes")) return "B.Des";
  if (category.startsWith("mtech")) return "M.Tech";
  if (category.startsWith("phd")) return "PhD";
  return "";
}

// ── Role / edit permission check ──────────────────────────────────────────────
/**
 * Returns true if the user's role allows editing for the given branch.
 * Previously inline in Facilities.jsx — now a single reusable function.
 */
export function canEditDepartment(role, branch) {
  const allowedRoles = ["HOD", "admin"];
  const rolePrefix = role.split(" ")[0];
  const branchRoleMap = {
    CSE: "(CSE)",
    ECE: "(ECE)",
    SM: "(SM)",
    ME: "(ME)",
    DS: "(Design)",
    "Natural Science": "(NS)",
  };
  return (
    allowedRoles.includes(rolePrefix) &&
    !!branchRoleMap[branch] &&
    role.includes(branchRoleMap[branch])
  );
}

// ── Department ID mapping ─────────────────────────────────────────────────────
/**
 * Maps branch code to department DB ID.
 * Previously duplicated as inline switch in FacilitiesDescriptive.jsx.
 */
export const BRANCH_DEPT_ID = {
  CSE: 51,
  ECE: 30,
  ME: 37,
  SM: 53,
  DS: 44,
  "Natural Science": 31,
};

// ── Branch name normalizer ────────────────────────────────────────────────────
/**
 * Normalizes branch codes for API usage.
 * Previously inline in Faculty.jsx.
 */
export function normalizeBranchForApi(branch) {
  if (branch === "DS") return "Design";
  if (branch === "Natural Science") return "Natural_Science";
  return branch;
}
