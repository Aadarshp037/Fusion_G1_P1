/**
 * components/tables/BrowseAnnouncements.jsx
 * Announcement browsing with branch tabs.
 * No API calls — Announcements sub-component handles data via service.
 */

import React, { useRef, useState, Suspense, lazy } from "react";
import { Container, Grid, Button, Group, Paper, Box, Loader } from "@mantine/core";
import { CaretLeft, CaretRight } from "@phosphor-icons/react";

const AnnouncementsTable = lazy(() => import("./AnnouncementsTable"));

const tabItems = ["ALL", "CSE", "ECE", "ME", "SM"];

export default function BrowseAnnouncements({ role }) {
  const [activeTab, setActiveTab] = useState("0");
  const tabsListRef = useRef(null);

  const handleTabChange = (direction) => {
    const newIndex = direction === "next"
      ? Math.min(+activeTab + 1, tabItems.length - 1)
      : Math.max(+activeTab - 1, 0);
    setActiveTab(String(newIndex));
  };

  return (
    <Container size="xl" py="lg">
      <Grid>
        <Grid.Col span={12}>
          <Group position="apart" align="center" mb="lg"
            style={{ flexWrap: "nowrap", width: "100%" }}>
            <Button onClick={() => handleTabChange("prev")} variant="subtle" p={0} mr="xs">
              <CaretLeft size={24} />
            </Button>
            <Box style={{ whiteSpace: "nowrap", display: "inline-block", width: "100%" }} ref={tabsListRef}>
              <Group spacing="sm">
                {tabItems.map((item, index) => (
                  <Button key={index} variant={activeTab === String(index) ? "filled" : "light"}
                    color="blue" onClick={() => setActiveTab(String(index))}>
                    {item}
                  </Button>
                ))}
              </Group>
            </Box>
            <Button onClick={() => handleTabChange("next")} variant="subtle" p={0} ml="xs">
              <CaretRight size={24} />
            </Button>
          </Group>
        </Grid.Col>
        <Grid.Col span={12}>
          <Suspense fallback={<Loader />}>
            <Paper withBorder p="lg" radius="md" shadow="sm" mt="md">
              <AnnouncementsTable branch={tabItems[+activeTab]} role={role} />
            </Paper>
          </Suspense>
        </Grid.Col>
      </Grid>
    </Container>
  );
}
