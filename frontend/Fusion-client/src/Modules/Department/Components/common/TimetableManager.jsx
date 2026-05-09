/**
 * components/common/TimetableManager.jsx
 * DEPT-UC-009 — Manage Timetable (Dept Admin uploads; HOD can view)
 * Updated to support external links and record deletion (User Request).
 */
import React, { useState, useEffect } from "react";
import {
  Card, Title, Button, Group, Select, TextInput,
  Table, Text, Stack, Alert, Divider, ActionIcon, SegmentedControl, Box,
} from "@mantine/core";
import { Trash, Link as LinkIcon, Table as TableIcon } from "@phosphor-icons/react";
import { fetchTimetable, submitTimetable, deleteTimetable } from "../../services/api";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

const emptySlot = () => ({
  day: "Monday", start_time: "", end_time: "", subject: "", room: "",
});

export default function TimetableManager() {
  const [mode,      setMode]      = useState("manual"); // "manual" or "link"
  const [entries,   setEntries]   = useState([emptySlot()]);
  const [ttLink,    setTtLink]    = useState("");
  const [saved,     setSaved]     = useState([]);
  const [message,   setMessage]   = useState("");
  const [error,     setError]     = useState("");
  const [loading,   setLoading]   = useState(true);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadSaved();
  }, []);

  const loadSaved = () => {
    setLoading(true);
    fetchTimetable()
      .then(res => setSaved(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  const updateSlot = (idx, field, value) => {
    setEntries(prev => prev.map((s, i) => i === idx ? { ...s, [field]: value } : s));
  };

  const addSlot = () => setEntries(prev => [...prev, emptySlot()]);
  const removeSlot = (idx) => setEntries(prev => prev.filter((_, i) => i !== idx));

  const hasConflict = () => {
    const valid = entries.filter(e => e.start_time && e.end_time);
    const sorted = [...valid].sort((a, b) => {
      if (a.day !== b.day) return a.day.localeCompare(b.day);
      return a.start_time.localeCompare(b.start_time);
    });
    for (let i = 0; i < sorted.length - 1; i++) {
      if (sorted[i].day === sorted[i + 1].day &&
        sorted[i].end_time > sorted[i + 1].start_time) {
        return true;
      }
    }
    return false;
  };

  const handleSubmit = async () => {
    setMessage(""); setError("");
    if (mode === "manual" && entries.length > 1 && hasConflict()) {
      setError("Conflict detected: overlapping time slots on the same day.");
      return;
    }
    if (mode === "link" && !ttLink) {
      setError("Please provide a valid timetable link.");
      return;
    }

    setSubmitting(true);
    try {
      const payload = mode === "manual" 
        ? { entries, is_link: false }
        : { entries: [], is_link: true, link: ttLink };
      
      await submitTimetable(payload);
      setMessage("Timetable saved successfully!");
      setEntries([emptySlot()]);
      setTtLink("");
      loadSaved();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to save timetable.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to remove this timetable?")) return;
    try {
      await deleteTimetable(id);
      loadSaved();
    } catch (err) {
      alert("Failed to delete timetable.");
    }
  };

  return (
    <Stack spacing="lg" mt="md">
      <Card withBorder shadow="sm" radius="md" p="lg">
        <Group position="apart" mb="md">
          <Title order={4}>Add New Timetable</Title>
          <SegmentedControl
            value={mode}
            onChange={setMode}
            data={[
              { label: <Group spacing="xs"><TableIcon size={16} />Manual</Group>, value: "manual" },
              { label: <Group spacing="xs"><LinkIcon size={16} />Link/URL</Group>, value: "link" },
            ]}
          />
        </Group>

        <Stack spacing="md">
          {mode === "manual" ? (
            <Stack spacing="xs">
              {entries.map((slot, idx) => (
                <Group key={idx} align="flex-end" grow mb="xs">
                  <Select label="Day" data={DAYS} value={slot.day} onChange={v => updateSlot(idx, "day", v)} />
                  <TextInput label="Start" placeholder="09:00" value={slot.start_time} onChange={e => updateSlot(idx, "start_time", e.target.value)} />
                  <TextInput label="End" placeholder="10:00" value={slot.end_time} onChange={e => updateSlot(idx, "end_time", e.target.value)} />
                  <TextInput label="Subject" placeholder="Course Name" value={slot.subject} onChange={e => updateSlot(idx, "subject", e.target.value)} />
                  <TextInput label="Room" placeholder="Room No" value={slot.room} onChange={e => updateSlot(idx, "room", e.target.value)} />
                  {entries.length > 1 && (
                    <ActionIcon color="red" onClick={() => removeSlot(idx)} mb={8}>
                      <Trash size={18} />
                    </ActionIcon>
                  )}
                </Group>
              ))}
              <Button variant="light" size="xs" onClick={addSlot} style={{ alignSelf: "flex-start" }}>+ Add Slot</Button>
            </Stack>
          ) : (
            <TextInput
              label="Timetable Link"
              placeholder="https://drive.google.com/file/d/..."
              description="Provide a link to the timetable PDF or Image"
              value={ttLink}
              onChange={(e) => setTtLink(e.target.value)}
              required
            />
          )}

          <Button onClick={handleSubmit} loading={submitting} mt="md">Save Timetable</Button>
        </Stack>
        {message && <Alert color="green" mt="sm">{message}</Alert>}
        {error   && <Alert color="red" mt="sm">{error}</Alert>}
      </Card>

      <Divider label="Saved Timetables" labelPosition="center" />
      {loading ? <Text c="dimmed" align="center">Loading...</Text> : saved.length === 0 ? (
        <Text c="dimmed" align="center">No timetables saved yet.</Text>
      ) : (
        saved.map((tt) => (
          <Card key={tt.id} withBorder shadow="xs" radius="md" p="md" mb="sm">
            <Group position="apart" mb="xs">
              <Stack spacing={2}>
                <Text fw={600} size="lg">{tt.department} Schedule</Text>
                <Text size="xs" c="dimmed">Uploaded on {new Date(tt.upload_date).toLocaleString()} by {tt.uploaded_by__user__username}</Text>
              </Stack>
              <ActionIcon color="red" variant="subtle" onClick={() => handleDelete(tt.id)}>
                <Trash size={20} />
              </ActionIcon>
            </Group>

            {tt.is_link ? (
              <Box p="md" style={{ border: "1px dashed #ced4da", borderRadius: 8, textAlign: "center" }}>
                <Text mb="sm">Timetable available via external link:</Text>
                <Button component="a" href={tt.link} target="_blank" variant="outline" leftIcon={<LinkIcon size={16} />}>
                  View Timetable File
                </Button>
              </Box>
            ) : (
              <Table withBorder withColumnBorders striped>
                <thead>
                  <tr><th>Day</th><th>Start</th><th>End</th><th>Subject</th><th>Room</th></tr>
                </thead>
                <tbody>
                  {tt.entries.map((e, i) => (
                    <tr key={i}>
                      <td>{e.day}</td><td>{e.start_time}</td><td>{e.end_time}</td>
                      <td>{e.subject}</td><td>{e.room}</td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            )}
          </Card>
        ))
      )}
    </Stack>
  );
}
