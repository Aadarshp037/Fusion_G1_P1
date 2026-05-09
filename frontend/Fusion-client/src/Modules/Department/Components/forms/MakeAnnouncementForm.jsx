/**
 * components/forms/MakeAnnouncementForm.jsx
 * Form component only. API call delegated to services/api.js.
 */

import React, { useState } from "react";
import {
  Textarea, Select, Button, Notification, Title, Paper, Stack, Container,
} from "@mantine/core";
import { createAnnouncement } from "../../services/api";

export default function MakeAnnouncementForm() {
  const [programme,    setProgramme]    = useState("");
  const [batch,        setBatch]        = useState("");
  const [department,   setDepartment]   = useState("");
  const [announcement, setAnnouncement] = useState("");
  const [loading,      setLoading]      = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [isSuccess,    setIsSuccess]    = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrorMessage("");
    setIsSuccess(false);

    if (!programme || !batch || !department || !announcement) {
      setErrorMessage("All fields are required.");
      setLoading(false);
      return;
    }

    const formData = new FormData();
    formData.append("programme",   programme);
    formData.append("batch",       batch);
    formData.append("department",  department);
    formData.append("message",     announcement);

    try {
      const response = await createAnnouncement(formData);   // ← service call
      if (response.status === 201) {
        setIsSuccess(true);
        setTimeout(() => {
          setProgramme(""); setBatch(""); setDepartment(""); setAnnouncement("");
          setIsSuccess(false);
        }, 2000);
      }
    } catch (error) {
      setErrorMessage(
        error.response?.data?.detail || "Error creating announcement. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container size="sm" py="xl">
      <Paper shadow="md" radius="md" p="xl" withBorder>
        <Title order={2} mb="md">Make an Announcement</Title>

        {errorMessage && (
          <Notification color="red" title="Error" mb="md">{errorMessage}</Notification>
        )}

        <form onSubmit={handleSubmit}>
          <Stack spacing="md">
            <Select label="Programme" placeholder="Select Programme" value={programme}
              onChange={setProgramme} data={["M.Tech", "B.Tech", "PhD", "Other"]} required />

            <Select label="Batch" placeholder="Select Batch" value={batch}
              onChange={setBatch} data={["All", "Year-1", "Year-2", "Year-3", "Year-4"]} required />

            <Select label="Department" placeholder="Select Department" value={department}
              onChange={setDepartment}
              data={["ALL", "CSE", "ECE", "ME", "SM", "Natural Science", "Design"]} required />

            <Textarea label="Announcement Details" placeholder="What is the announcement?"
              value={announcement} onChange={(e) => setAnnouncement(e.target.value)}
              required autosize minRows={3} />

            <Button type="submit" fullWidth loading={loading} size="md"
              style={{ backgroundColor: isSuccess ? "#2BB673" : undefined }}>
              {loading ? "Submitting..." : isSuccess ? "Submitted ✓" : "Submit"}
            </Button>
          </Stack>
        </form>
      </Paper>
    </Container>
  );
}
