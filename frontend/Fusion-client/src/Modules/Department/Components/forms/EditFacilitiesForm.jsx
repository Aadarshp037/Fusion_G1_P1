/**
 * components/forms/EditFacilitiesForm.jsx
 * Manages department contact, labs, and facilities editing.
 * All API calls delegated to services/api.js.
 * Previously: EditFacilities.jsx had 5 inline axios calls.
 */

import React, { useState, useEffect, useRef } from "react";
import PropTypes from "prop-types";
import {
  TextInput, Button, Container, Title, Divider, Paper,
  Notification, Group, Center, Grid, Badge, Checkbox, FileInput,
} from "@mantine/core";
import { IconCheck, IconX, IconPhoto, IconTrash } from "@tabler/icons-react";
import {
  fetchLabs, createLab, deleteLabs,
  updateDepartmentInfo, fetchFacilities, createFacility,
} from "../../services/api";
import FacilityGalleryTable from "../tables/FacilityGalleryTable";

function GoBackButton({ setIsEditing }) {
  return (
    <Group position="left" mb="md">
      <Button variant="filled" color="indigo" onClick={() => setIsEditing(false)}>
        Go Back
      </Button>
    </Group>
  );
}
GoBackButton.propTypes = { setIsEditing: PropTypes.func.isRequired };

export default function EditFacilitiesForm({ setIsEditing, branch }) {
  // ── Contact info state ─────────────────────────────────────────────────────
  const [phoneNumber,   setPhoneNumber]   = useState("");
  const [email,         setEmail]         = useState("");
  const [contactLoading, setContactLoad] = useState(false);
  const [contactSuccess, setContactOk]   = useState(false);
  const [errorMessage,  setErrorMessage]  = useState("");

  // ── Lab state ──────────────────────────────────────────────────────────────
  const [labName,     setLabName]     = useState("");
  const [labCapacity, setLabCapacity] = useState("");
  const [labLocation, setLabLocation] = useState("");
  const [labLoading,  setLabLoading]  = useState(false);
  const [labSuccess,  setLabSuccess]  = useState(false);
  const [labs,        setLabs]        = useState([]);
  const [selectedLabs, setSelectedLabs] = useState([]);
  const scrollRef = useRef(null);

  // ── Facility state ─────────────────────────────────────────────────────────
  const [facilityName,     setFacilityName]     = useState("");
  const [facilityLocation, setFacilityLocation] = useState("");
  const [facilityAmount,   setFacilityAmount]   = useState("");
  const [facilityPicture,  setFacilityPicture]  = useState(null);
  const [facilityLoading,  setFacilityLoading]  = useState(false);

  // ── Load labs ──────────────────────────────────────────────────────────────
  useEffect(() => {
    fetchLabs()
      .then(({ data }) => setLabs(data.filter((l) => l.department === branch)))
      .catch((e) => console.error("Error fetching labs:", e));
  }, [branch]);

  // ── Handlers ───────────────────────────────────────────────────────────────
  const handleContactSubmit = async (e) => {
    e.preventDefault();
    setContactLoad(true);
    try {
      await updateDepartmentInfo({
        phone_number: phoneNumber,
        email,
        department: branch === "DS" ? "Design" : branch,
      });
      setContactOk(true);
      setPhoneNumber(""); setEmail("");
      setTimeout(() => setContactOk(false), 2000);
    } catch (err) {
      setErrorMessage(err.response?.data?.detail || "Error updating data.");
    } finally {
      setContactLoad(false);
    }
  };

  const handleLabSubmit = async (e) => {
    e.preventDefault();
    setLabLoading(true);
    try {
      await createLab({ name: labName, capacity: labCapacity, location: labLocation, department: branch });
      setLabSuccess(true);
      setLabName(""); setLabCapacity(""); setLabLocation("");
      const { data } = await fetchLabs();
      setLabs(data.filter((l) => l.department === branch));
      setTimeout(() => setLabSuccess(false), 2000);
    } catch (err) {
      setErrorMessage(err.response?.data?.detail || "Error adding lab.");
    } finally {
      setLabLoading(false);
    }
  };

  const handleLabSelection = (id) =>
    setSelectedLabs((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]);

  const handleDeleteLabs = async () => {
    if (!selectedLabs.length) { alert("No labs selected."); return; }
    try {
      await deleteLabs(selectedLabs);
      const { data } = await fetchLabs();
      setLabs(data.filter((l) => l.department === branch));
      setSelectedLabs([]);
    } catch (err) {
      setErrorMessage(err.response?.data?.detail || "Error deleting labs.");
    }
  };

  const handleFacilitySubmit = async (e) => {
    e.preventDefault();
    setFacilityLoading(true);
    const fd = new FormData();
    fd.append("name", facilityName); fd.append("branch", branch);
    fd.append("location", facilityLocation); fd.append("amount", facilityAmount);
    if (facilityPicture) fd.append("picture", facilityPicture);
    try {
      await createFacility(fd);
      setFacilityName(""); setFacilityLocation(""); setFacilityPicture(null); setFacilityAmount("");
    } catch (err) {
      setErrorMessage(err.response?.data?.detail || "Error adding facility.");
    } finally {
      setFacilityLoading(false);
    }
  };

  return (
    <div>
      <GoBackButton setIsEditing={setIsEditing} />
      <Container size="xl">
        {errorMessage && (
          <Notification icon={<IconX size={18} />} color="red" mb="sm">{errorMessage}</Notification>
        )}
        <Divider my="xl" />
        <Grid gutter="md" mt="xl">
          {/* Contact form */}
          <Grid.Col xs={12} md={5}>
            <Paper withBorder shadow="sm" p="lg" radius="md">
              <Title order={5} mb="sm">Update Department Contact</Title>
              <form onSubmit={handleContactSubmit}>
                <TextInput label="Phone Number" value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)} mb="xs" />
                <TextInput label="Email" value={email}
                  onChange={(e) => setEmail(e.target.value)} mb="xs" />
                <Button type="submit" loading={contactLoading} color="indigo" mt="sm" fullWidth>
                  Update
                </Button>
                {contactSuccess && (
                  <Notification icon={<IconCheck size={18} />} color="green" mt="sm">
                    Information updated successfully!
                  </Notification>
                )}
              </form>
            </Paper>
          </Grid.Col>

          {/* Lab + Facility forms */}
          <Grid.Col xs={12} md={5}>
            <Paper withBorder shadow="sm" p="lg" radius="md">
              <Title order={5} mb="sm">Add Lab</Title>
              <form onSubmit={handleLabSubmit}>
                <TextInput label="Lab Name" value={labName} onChange={(e) => setLabName(e.target.value)} mb="xs" />
                <TextInput label="Lab Capacity" value={labCapacity} onChange={(e) => setLabCapacity(e.target.value)} mb="xs" />
                <TextInput label="Lab Location" value={labLocation} onChange={(e) => setLabLocation(e.target.value)} mb="xs" />
                <Button type="submit" loading={labLoading} color="indigo" fullWidth>Add Lab</Button>
                {labSuccess && (
                  <Notification icon={<IconCheck size={18} />} color="green" mt="sm">Lab added!</Notification>
                )}
              </form>
            </Paper>

            <Paper withBorder shadow="sm" p="lg" radius="md" mt="md">
              <Title order={4} mb="md">Add Facility</Title>
              <form onSubmit={handleFacilitySubmit}>
                <TextInput label="Facility Name" value={facilityName}
                  onChange={(e) => setFacilityName(e.target.value)} mb="xs" />
                <TextInput label="Facility Location" value={facilityLocation}
                  onChange={(e) => setFacilityLocation(e.target.value)} mb="xs" />
                <TextInput label="Amount" value={facilityAmount} type="number" min={0}
                  onChange={(e) => setFacilityAmount(e.target.value)} mb="xs" />
                <FileInput label="Facility Picture" placeholder="Choose a file"
                  value={facilityPicture} onChange={setFacilityPicture}
                  accept="image/*" mb="xs" icon={<IconPhoto size={14} />} clearable />
                <Button type="submit" loading={facilityLoading} color="indigo" fullWidth>
                  Add Facility
                </Button>
              </form>
            </Paper>
          </Grid.Col>
        </Grid>

        {/* Manage Labs */}
        <Divider my="xl" />
        <Title order={4} mb="md">Manage Labs</Title>
        <div style={{ display: "flex", overflowX: "auto", paddingBottom: "1rem", gap: "16px" }} ref={scrollRef}>
          {labs.map((lab) => {
            const isSelected = selectedLabs.includes(lab.id);
            return (
              <Paper key={lab.id} withBorder shadow="xs" p="md" radius="md"
                style={{ width: 250, flexShrink: 0, cursor: "pointer",
                  border: isSelected ? "2px solid #4c6ef5" : "1px solid #ced4da" }}
                onClick={() => handleLabSelection(lab.id)}>
                <Group position="apart" mb="xs">
                  <Title order={6}>{lab.name}</Title>
                  <Checkbox checked={isSelected} onChange={() => handleLabSelection(lab.id)} color="indigo" />
                </Group>
                <Badge color="gray" mb="xs">Capacity: {lab.capacity}</Badge>
                <Badge color="gray">{lab.location}</Badge>
              </Paper>
            );
          })}
        </div>
        {selectedLabs.length > 0 && (
          <Center>
            <Button variant="filled" color="red" leftIcon={<IconTrash size={18} />}
              onClick={handleDeleteLabs} size="md" radius="md">
              Delete Selected Labs
            </Button>
          </Center>
        )}

        {/* Manage Facilities */}
        <Divider my="xl" />
        <Title order={4} mb="md">Manage Facilities</Title>
        <FacilityGalleryTable branch={branch} />
      </Container>
    </div>
  );
}

EditFacilitiesForm.propTypes = {
  setIsEditing: PropTypes.func.isRequired,
  branch:       PropTypes.string.isRequired,
};
