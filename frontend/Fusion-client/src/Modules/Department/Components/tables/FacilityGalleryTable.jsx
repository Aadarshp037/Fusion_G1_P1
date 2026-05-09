/**
 * components/tables/FacilityGalleryTable.jsx
 * Displays facilities for a branch with delete capability.
 * API calls via services/api.js — no direct axios.
 * Previously: FacilityGallery.jsx had 2 inline axios calls
 * and a hardcoded http://127.0.0.1:8000 URL.
 */

import React, { useState, useEffect } from "react";
import PropTypes from "prop-types";
import {
  Notification, LoadingOverlay, Stack, Image, Center, Space, Group, Table, Box, Text,
} from "@mantine/core";
import { IconTrash } from "@tabler/icons-react";
import { host } from "../../../../routes/globalRoutes";
import { fetchFacilities, deleteFacilities } from "../../services/api";

export default function FacilityGalleryTable({ branch }) {
  const [facilities,         setFacilities]        = useState([]);
  const [selectedFacilities, setSelectedFacilities] = useState([]);
  const [loading,            setLoading]           = useState(false);
  const [errorMessage,       setErrorMessage]      = useState("");

  const loadFacilities = async () => {
    setLoading(true);
    try {
      const { data } = await fetchFacilities();           // ← service call
      setFacilities(data.filter((f) => f.branch === branch));
    } catch {
      setErrorMessage("Error fetching facilities. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadFacilities(); }, [branch]);

  const toggleSelect = (id) =>
    setSelectedFacilities((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id],
    );

  const handleDelete = async () => {
    if (!selectedFacilities.length) { alert("No facilities selected."); return; }
    setLoading(true);
    try {
      await deleteFacilities(selectedFacilities);         // ← service call
      await loadFacilities();
      setSelectedFacilities([]);
    } catch (err) {
      setErrorMessage(err.response?.data?.detail || "Error deleting facilities.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container size="lg" py="md" pos="relative">
      {errorMessage && <Notification color="red" mb="sm">{errorMessage}</Notification>}
      <LoadingOverlay visible={loading} overlayBlur={2} />

      <Paper withBorder radius="md" p="md" shadow="sm">
        <div style={{ overflowX: "auto" }}>
          <Table highlightOnHover verticalSpacing="md" horizontalSpacing="lg">
            <thead style={{ backgroundColor: "#f8f9fa" }}>
              <tr>
                <th style={{ width: 40, borderRadius: '8px 0 0 0' }}>Select</th>
                <th>Preview</th>
                <th>Facility Name</th>
                <th>Location</th>
                <th>Amount (Qty)</th>
                <th style={{ borderRadius: '0 8px 0 0' }}>Branch</th>
              </tr>
            </thead>
            <tbody>
              {facilities.map((facility) => {
                const isSelected = selectedFacilities.includes(facility.id);
                return (
                  <tr 
                    key={facility.id} 
                    style={{ cursor: 'pointer', backgroundColor: isSelected ? "#f1f3f5" : "transparent" }}
                    onClick={() => toggleSelect(facility.id)}
                  >
                    <td>
                      <Checkbox 
                        checked={isSelected} 
                        onChange={(e) => { e.stopPropagation(); toggleSelect(facility.id); }} 
                        color="indigo" 
                      />
                    </td>
                    <td>
                      {facility.picture ? (
                        <Image
                          src={`${host}${facility.picture}`}
                          alt={facility.name}
                          width={80}
                          height={50}
                          fit="cover"
                          radius="xs"
                          withPlaceholder
                        />
                      ) : (
                        <Box sx={{ width: 80, height: 50, backgroundColor: '#f1f3f5', display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: '4px' }}>
                          <Text size="xs" color="dimmed">No Image</Text>
                        </Box>
                      )}
                    </td>
                    <td>
                      <Text size="sm" weight={600}>{facility.name}</Text>
                    </td>
                    <td>
                      <Badge color="gray" variant="outline" size="sm">{facility.location || "N/A"}</Badge>
                    </td>
                    <td>
                      <Text size="sm" weight={500}>{facility.amount || 0}</Text>
                    </td>
                    <td>
                      <Badge color="blue" variant="light" size="sm">{facility.branch}</Badge>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </Table>
        </div>
      </Paper>

      {selectedFacilities.length > 0 && (
        <>
          <Space h="xl" />
          <Center>
            <Button variant="filled" color="red" leftIcon={<IconTrash size={18} />}
              onClick={handleDelete} loading={loading} size="md" radius="md">
              Delete Selected Facilities
            </Button>
          </Center>
        </>
      )}
    </Container>
  );
}

FacilityGalleryTable.propTypes = { branch: PropTypes.string.isRequired };
