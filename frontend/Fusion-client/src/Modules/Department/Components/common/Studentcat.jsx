/**
 * components/common/Studentcat.jsx
 * Student category browser with programme/year selection.
 * API via services/api.js. Year and programme logic via utils/helpers.
 * Previously: inline fetch() + mutable global `year` variable.
 */

import React, { useState, useEffect, lazy } from "react";
import PropTypes from "prop-types";
import { Link } from "react-router-dom";
import {
  Button, Card, Collapse, Text, Title, Grid, Group,
} from "@mantine/core";
import { CaretDown, CaretUp } from "@phosphor-icons/react";
import { fetchStudentsByBid } from "../../services/api";
import { getAcademicYear, getProgrammeFromCategory } from "../../utils/helpers";

const SpecialTable = lazy(() => import("./SpecialTable"));

const columns = [
  { accessorKey: "id", header: "Roll",
    cell: ({ row }) => (
      <Link to={`/profile/${row.original.id}`} style={{ textDecoration: "none", color: "blue" }}>
        {row.original.id}
      </Link>
    ),
  },
  { accessorKey: "first_name",    header: "Name" },
  { accessorKey: "specialization", header: "Department" },
  { accessorKey: "programme",     header: "Programme" },
  { accessorKey: "batch",         header: "Batch" },
  { accessorKey: "hall_no",       header: "Hostel" },
  { accessorKey: "room_no",       header: "Room No" },
];

export default function Studentcat({ branch }) {
  const [openCategory,    setOpenCategory]    = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [studentData,     setStudentData]     = useState([]);
  const [loading,         setLoading]         = useState(false);
  const isDS = branch === "DS";

  useEffect(() => {
    if (!selectedCategory) return;
    const programme = getProgrammeFromCategory(selectedCategory);   // ← helper
    const baseYear  = getAcademicYear();                            // ← helper
    const yearOffset = parseInt(selectedCategory.slice(-1), 10) - 1;
    const resolvedYear = baseYear - yearOffset;

    setLoading(true);
    setStudentData([]);

    fetchStudentsByBid(`${selectedCategory}${branch}`)              // ← service
      .then(({ data }) => {
        setStudentData(data?.[programme]?.[resolvedYear]?.[branch] || []);
      })
      .catch((e) => console.error("Error fetching students:", e))
      .finally(() => setLoading(false));
  }, [selectedCategory, branch]);

  return (
    <div style={{ margin: "20px" }}>
      <Text size="xl" weight={700} mb="md">Student Categories</Text>
      <Grid gutter={20}>
        {["phd", "mtech", "btech"].map((cat) => (
          <Grid.Col key={cat} span={4}>
            <Card shadow="sm" onClick={() => setOpenCategory(openCategory === cat ? null : cat)}>
              <Group position="apart">
                <Text size="lg" weight={600}>{cat.toUpperCase()} Students</Text>
                {openCategory === cat ? <CaretUp size={18} /> : <CaretDown size={18} />}
              </Group>
              <Collapse in={openCategory === cat}>
                {cat === "phd" && (
                  <Button variant="outline" mt="sm" onClick={() => setSelectedCategory("phd1")}>
                    PhD {branch} Students
                  </Button>
                )}
                {cat === "mtech" &&
                  ["mtech1", "mtech2"].map((item) => (
                    <Button key={item} variant="outline" mt="sm" onClick={() => setSelectedCategory(item)}>
                      M.Tech {item.slice(-1)} Year
                    </Button>
                  ))}
                {cat === "btech" &&
                  [1, 2, 3, 4].map((k) => (
                    <Button key={k} variant="outline" mt="sm"
                      onClick={() => setSelectedCategory(isDS ? `bdes${k}` : `btech${k}`)}>
                      {isDS ? `B.Des ${k} Year` : `B.Tech ${k} Year`}
                    </Button>
                  ))}
              </Collapse>
            </Card>
          </Grid.Col>
        ))}
      </Grid>
      {loading ? (
        <Text>Loading data...</Text>
      ) : (
        selectedCategory && (
          <SpecialTable title="Student" columns={columns} data={studentData} rowOptions={["50", "60", "70"]} />
        )
      )}
    </div>
  );
}

Studentcat.propTypes = { branch: PropTypes.string.isRequired };
