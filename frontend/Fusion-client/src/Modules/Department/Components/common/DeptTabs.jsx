/**
 * components/common/DeptTabs.jsx
 * Unified department tab navigator.
 * Public info tabs (About Us, Faculty, Students, Announcements, Alumni, Facilities)
 * are always visible. Role-gated action tabs are appended per user roles.
 * Replaces the old separate top-bar in DepartmentPage.
 */
import React, { useState, useEffect, Suspense, lazy } from "react";
import { useLocation } from "react-router-dom";
import { Button, Flex, Tabs, Text, Title, Box, Paper } from "@mantine/core";
import { CaretLeft, CaretRight } from "@phosphor-icons/react";
import PropTypes from "prop-types";

// Public info tabs
const AboutUs            = lazy(() => import("./AboutUs"));
const Facilities         = lazy(() => import("./Facilities"));
const Faculty            = lazy(() => import("./Faculty"));
const Studentcat         = lazy(() => import("./Studentcat"));
const Alumnicat          = lazy(() => import("./Alumnicat"));
const BrowseAnnouncements = lazy(() => import("../tables/BrowseAnnouncements"));

// Role-gated action tabs
const MakeAnnouncementForm   = lazy(() => import("../forms/MakeAnnouncementForm"));
const FeedbackForm           = lazy(() => import("../forms/FeedbackForm"));
const StockRequestForm       = lazy(() => import("../forms/StockRequestForm"));
const StockApprovalPanel     = lazy(() => import("../tables/StockApprovalPanel"));
const StockIssuancePanel     = lazy(() => import("../tables/StockIssuancePanel"));
const ViewFeedback           = lazy(() => import("./ViewFeedback"));
const DeptChangeApprovalPanel = lazy(() => import("../tables/DeptChangeApprovalPanel"));
const TimetableManager       = lazy(() => import("./TimetableManager"));
const LabFacilitiesPanel     = lazy(() => import("./LabFacilitiesPanel"));

function DeptTabs({ branch, userBranch, roles }) {
  // Build tab list: always show public tabs, then role-gated tabs
  const buildTabs = () => {
    const r = roles.map(role => role.toLowerCase());
    const tabs = [
      { key: "about",         title: "About Us" },
      { key: "faculty",       title: "Faculty" },
      { key: "students",      title: "Students" },
      { key: "announcements", title: "Announcements" },
      { key: "alumni",        title: "Alumni" },
    ];

    // Show Facilities only if NOT a logged-in department actor (Faculty/HOD) to avoid redundancy with "My Lab Stock"
    if (!r.includes("faculty") && !r.includes("hod")) {
      tabs.push({ key: "facilities",    title: "Facilities" });
    }


    if (r.includes("faculty") || r.includes("hod") || r.includes("dept_admin"))
      tabs.push({ key: "make_ann",     title: "Make Announcement" });

    if (r.includes("student") || r.includes("faculty")) {
      // Conflict of Interest: HOD/DeptAdmin should not provide feedback to their own department (UC-008 Safeguard)
      const isAuthorityOfThisDept = (r.includes("hod") || r.includes("dept_admin")) && branch === userBranch;
      if (!isAuthorityOfThisDept) {
        tabs.push({ key: "feedback",     title: "Provide Feedback" });
      }
    }

    if (r.includes("faculty") || r.includes("hod"))
      tabs.push({ key: "req_stock",    title: "Request Stock" });

    if (r.includes("hod"))
      tabs.push({ key: "appr_stock",   title: "Approve Stock" });

    if (r.includes("dept_admin"))
      tabs.push({ key: "issue_stock",  title: "Issue Stock" });

    if (r.includes("hod") || r.includes("dept_admin"))
      tabs.push({ key: "view_fb",      title: "Review Feedback" });

    if (r.includes("hod"))
      tabs.push({ key: "review_chg",   title: "Review Changes" });

    if (r.includes("dept_admin"))
      tabs.push({ key: "timetable",    title: "Manage Timetable" });

    if (r.includes("faculty") || r.includes("hod"))
      tabs.push({ key: "lab_view",     title: "Lab Stock" });



    return tabs;
  };


  const tabItems = buildTabs();
  const [activeIdx, setActiveIdx] = useState(0);
  const location = useLocation();

  // Sync activeIdx with ?tab parameter from URL (for notification redirection)
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const tabKey = params.get("tab");
    if (tabKey) {
      const idx = tabItems.findIndex(item => item.key === tabKey);
      if (idx !== -1) setActiveIdx(idx);
    }
  }, [location.search, tabItems.length]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleTabChange = (direction) => {
    const next = direction === "next"
      ? Math.min(activeIdx + 1, tabItems.length - 1)
      : Math.max(activeIdx - 1, 0);
    setActiveIdx(next);
  };

  const renderContent = () => {
    const key = tabItems[activeIdx]?.key;
    return (
      <Suspense fallback={<Text c="dimmed">Loading...</Text>}>
        {key === "about"         && <AboutUs branch={branch} roles={roles} />}
        {key === "faculty"       && <Faculty branch={branch} />}
        {key === "students"      && <Studentcat branch={branch} />}
        {key === "announcements" && <BrowseAnnouncements role={roles[0]} />}
        {key === "alumni"        && <Alumnicat />}
        {key === "facilities"    && <Facilities branch={branch} roles={roles} />}
        {key === "make_ann"      && <MakeAnnouncementForm />}
        {key === "feedback"      && <FeedbackForm branch={userBranch || branch} />}
        {key === "req_stock"     && <StockRequestForm />}
        {key === "appr_stock"    && <StockApprovalPanel />}
        {key === "issue_stock"   && <StockIssuancePanel />}
        {key === "view_fb"       && <ViewFeedback branch={userBranch || branch} role={roles[0]} />}
        {key === "review_chg"    && <DeptChangeApprovalPanel />}
        {key === "timetable"     && <TimetableManager />}
        {key === "lab_view"      && <LabFacilitiesPanel branch={branch} />}
      </Suspense>
    );
  };

  return (
    <Box px="md" py="xl">
      <Title order={2} mb="lg" fw={600} c="blue.7">
        Welcome to {branch} Department
      </Title>
      <Flex align="center" gap="xs" mb="md">
        <Button onClick={() => handleTabChange("prev")} variant="light" size="sm" color="blue">
          <CaretLeft size={20} />
        </Button>
        <Box className="hide-scrollbar" style={{ display: "flex", flexWrap: "nowrap", overflowX: "auto", maxWidth: "calc(100% - 100px)" }}>
          <Tabs
            value={String(activeIdx)}
            onChange={(v) => setActiveIdx(Number(v))}
            color="blue"
            variant="pills"
            radius="lg"
            keepMounted={false}
            style={{ whiteSpace: "nowrap" }}
          >
            <Tabs.List style={{ flexWrap: "nowrap" }}>
              {tabItems.map((item, index) => (
                <Tabs.Tab
                  value={String(index)}
                  key={item.key}
                  style={{ marginRight: 8, fontWeight: 600 }}
                >
                  {item.title}
                </Tabs.Tab>
              ))}
            </Tabs.List>
          </Tabs>
        </Box>
        <Button onClick={() => handleTabChange("next")} variant="light" size="sm" color="blue">
          <CaretRight size={20} />
        </Button>
      </Flex>
      <Paper withBorder shadow="sm" radius="md" p="md" w="100%">
        {renderContent()}
      </Paper>
    </Box>
  );
}

DeptTabs.propTypes = {
  branch:     PropTypes.string.isRequired,
  userBranch: PropTypes.string,
  roles:      PropTypes.arrayOf(PropTypes.string),
};
DeptTabs.defaultProps = { roles: [], userBranch: null };

export default DeptTabs;
