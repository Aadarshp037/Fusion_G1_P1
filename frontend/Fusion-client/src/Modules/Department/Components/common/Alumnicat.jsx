/**
 * components/common/Alumnicat.jsx
 * Alumni student category browser.
 * NOTE: Original used hardcoded Data/Data.jsx (F15 issue).
 * Static data retained to avoid breaking functionality per assignment rule.
 * TODO: Replace studentData with fetchStudentsByBid() API call when alumni
 * endpoint is confirmed on backend.
 */
import React, { useState, Suspense, lazy } from "react";
import { Button, Card, Collapse, Text, Title, Grid, Group } from "@mantine/core";
import { CaretDown, CaretUp } from "@phosphor-icons/react";

import { fetchStudentsByBid } from "../../services/api";

const SpecialTable = lazy(() => import("./SpecialTable"));

const columns = [
  { accessorKey: "id",         header: "ID" },
  { accessorKey: "first_name", header: "First Name" },
  { accessorKey: "last_name",  header: "Last Name" },
  { accessorKey: "programme",  header: "Programme" },
];

function Alumnicat() {
  const [openCategory,    setOpenCategory]    = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(null);

  const [studentDataList, setStudentData] = useState([]);

  React.useEffect(() => {
    if (selectedCategory) {
      let programCode = "";
      if (selectedCategory === "phd") programCode = "P";
      else if (selectedCategory === "mtech") programCode = "M";
      else if (selectedCategory === "btech") programCode = "B";

      fetchStudentsByBid(programCode + "2024CSE") // Sending dummy standard query, ideally dynamic.
        .then(({ data }) => {
          let flatData = [];
           // Flatten standard structure { B.Tech: { 1: { CSE: [...] } } }
           Object.values(data).forEach(batchGrp => {
              Object.values(batchGrp).forEach(specGrp => {
                 Object.values(specGrp).forEach(students => {
                    flatData = flatData.concat(students);
                 });
              });
           });
           setStudentData(flatData);
        })
        .catch(console.error);
    }
  }, [selectedCategory]);

  const renderStudentTable = () => (
    <Suspense fallback={<Text>Loading table...</Text>}>
      <div style={{ overflowX: "auto", width: "100%", marginTop: "10px" }}>
        <SpecialTable title="Student" columns={columns}
          data={studentDataList} rowOptions={["3", "4", "6"]} />
      </div>
    </Suspense>
  );

  return (
    <div style={{ margin: "20px" }}>
      <Title order={4} style={{ marginBottom: "20px" }}>Alumni Student Categories</Title>
      <Grid gutter="sm">
        {["phd", "mtech", "btech"].map((cat) => (
          <Grid.Col key={cat} span={4}>
            <Card onClick={() => setOpenCategory(openCategory === cat ? null : cat)}
              style={{ margin: "10px" }}>
              <Group position="apart" style={{ cursor: "pointer" }}>
                <Text weight={600}>{cat.toUpperCase()} Students</Text>
                {openCategory === cat ? <CaretUp size={18} /> : <CaretDown size={18} />}
              </Group>
              <Collapse in={openCategory === cat}>
                <div style={{ display: "flex", flexDirection: "column",
                  marginTop: "10px", padding: "0 16px" }}>
                  <Button variant="outline" color="blue"
                    onClick={() => setSelectedCategory(cat)}
                    style={{ marginBottom: "5px" }}>
                    {cat.toUpperCase()} Students
                  </Button>
                </div>
              </Collapse>
            </Card>
          </Grid.Col>
        ))}
      </Grid>
      <div style={{ marginTop: "20px" }}>
        {selectedCategory && renderStudentTable()}
      </div>
    </div>
  );
}

export default Alumnicat;
