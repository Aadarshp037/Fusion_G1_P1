/**
 * components/forms/FeedbackForm.jsx
 * Form component only. API call delegated to services/api.js.
 */

import React, { useState } from "react";
import {
  Textarea, Select, Button, Notification, Title, Paper, Stack, Container,
} from "@mantine/core";
import { submitFeedback } from "../../services/api";

export default function FeedbackForm() {
  const [feedback,            setFeedback]           = useState("");
  const [rating,              setRating]             = useState("Good");
  const [selectedDepartment,  setSelectedDepartment] = useState("");
  const [loading,             setLoading]            = useState(false);
  const [errorMessage,        setErrorMessage]       = useState("");
  const [isSuccess,           setIsSuccess]          = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrorMessage("");

    try {
      await submitFeedback({ department: selectedDepartment, rating, remark: feedback }); // ← service
      setIsSuccess(true);
      setFeedback(""); setRating("Poor"); setSelectedDepartment("");
      setTimeout(() => setIsSuccess(false), 2000);
    } catch (error) {
      setErrorMessage(
        error.response?.data?.detail || "Error submitting feedback. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container size="sm" py="xl">
      <Paper shadow="md" radius="md" p="xl" withBorder>
        <Title order={2} mb="md">Department Feedback</Title>

        {errorMessage && (
          <Notification color="red" title="Error" mb="md">{errorMessage}</Notification>
        )}
        {isSuccess && (
          <Notification color="green" title="Success" mb="md">Feedback submitted!</Notification>
        )}

        <form onSubmit={handleSubmit}>
          <Stack spacing="md">
            <Textarea label="Remark" placeholder="Enter your feedback..."
              value={feedback} onChange={(e) => setFeedback(e.target.value)}
              required autosize minRows={3} />

            <Select label="Rating" value={rating} onChange={setRating}
              data={["Poor", "Good", "Excellent"]} required />

            <Select label="Select Department" value={selectedDepartment}
              onChange={setSelectedDepartment}
              data={[
                { value: "CSE", label: "CSE" }, { value: "ECE", label: "ECE" },
                { value: "ME",  label: "ME" },  { value: "SM",  label: "SM" },
                { value: "BDES", label: "BDES" },
                { value: "LA", label: "Liberal Arts" },
                { value: "Natural Science", label: "Natural Science" },
              ]} required />

            <Button type="submit" fullWidth loading={loading} size="md">
              {loading ? "Submitting..." : "Submit Feedback"}
            </Button>
          </Stack>
        </form>
      </Paper>
    </Container>
  );
}
