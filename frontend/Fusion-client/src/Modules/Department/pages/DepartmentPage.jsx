/**
 * pages/DepartmentPage.jsx
 * Unified department page: role-based via user_roles array.
 * All feature tabs now live inside DeptTabs. This page only holds
 * the header (title, dept selector, notifications) and DeptTabs.
 */
import React, { Suspense, useRef, useState, useEffect } from "react";
import { Container, Grid, Menu, Button, Group, Title, Loader, Text } from "@mantine/core";
import { fetchUserDepartment } from "../services/api";

const DeptTabs       = React.lazy(() => import("../components/common/DeptTabs"));
const NotificationBell = React.lazy(() => import("../components/common/NotificationBell"));

const departments = [
  { title: "CSE Department",    id: "3", code: "CSE" },
  { title: "ECE Department",    id: "4", code: "ECE" },
  { title: "ME Department",     id: "5", code: "ME" },
  { title: "SM Department",     id: "6", code: "SM" },
  { title: "Design Department", id: "7", code: "DS" },
  { title: "Liberal Arts Dept", id: "8", code: "LA" },
  { title: "NaturalScience",    id: "9", code: "NS" },
];

export default function DepartmentPage() {
  const [roles,    setRoles]    = useState([]);   // e.g. ["hod","faculty"] or ["student"]
  const [branch,   setBranch]   = useState(null);
  const [loading,  setLoading]  = useState(true);
  const [error,    setError]    = useState(null);
  // Which dept tab the user is browsing (they may switch dept from dropdown)
  const [viewBranch, setViewBranch] = useState(null);

  useEffect(() => {
    fetchUserDepartment()
      .then(({ data }) => {
        // Support both new user_roles list and legacy user_designation string
        const r = data.user_roles || (data.user_designation ? [data.user_designation] : ["staff"]);
        setRoles(r);
        setBranch(data.department);
        setViewBranch(data.department);
      })
      .catch((err) => { console.error(err); setError("Failed to fetch department data"); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader />;
  if (error)   return <Text color="red">{error}</Text>;

  const currentDept = departments.find((d) => d.code === viewBranch);

  return (
    <Container fluid>
      <Grid>
        <Grid.Col span={12}>
          <Group position="apart" align="center" mb="lg" style={{ flexWrap: "nowrap" }}>
            <Title order={2} style={{ color: "#1C6FB1", cursor: "default" }}>
              Department Portal
            </Title>
            <Group spacing="sm" style={{ marginLeft: "auto" }}>
              <Suspense fallback={null}><NotificationBell /></Suspense>
              {/* Department display — locked to user's assigned department */}
              <Title order={4} color="gray.6" style={{ marginRight: "20px" }}>
                {currentDept?.title || branch || "Department"}
              </Title>
            </Group>

          </Group>
        </Grid.Col>

        <Grid.Col span={12}>
          {viewBranch ? (
            <Suspense fallback={<Loader />}>
              <DeptTabs branch={viewBranch} userBranch={branch} roles={roles} />
            </Suspense>
          ) : (
            <Text>Select a department to view.</Text>
          )}
        </Grid.Col>
      </Grid>
    </Container>
  );
}
