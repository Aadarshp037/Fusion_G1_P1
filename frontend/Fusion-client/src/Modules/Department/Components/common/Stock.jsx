/**
 * components/common/Stock.jsx
 * Displays department stock/inventory table.
 * NOTE: Uses static stockData placeholder (Issue F16 — tech debt).
 * TODO: Replace with real backend API endpoint when available.
 */
import React, { lazy } from "react";

import { fetchStockItems } from "../../services/api";

const SpecialTable = lazy(() => import("./SpecialTable"));

const columns = [
  { accessorKey: "name",        header: "Products" },
  { accessorKey: "quantity",    header: "Quantity" },
];

function Stock() {
  const [stockdata, setStockData] = React.useState([]);

  React.useEffect(() => {
    fetchStockItems()
      .then(({ data }) => setStockData(data))
      .catch((e) => console.error(e));
  }, []);

  return (
    <div style={{ overflowX: "auto", width: "100%", marginTop: "10px" }}>
      <SpecialTable title="Stock" columns={columns}
        data={stockdata} rowOptions={["3", "4", "6"]} />
    </div>
  );
}

export default Stock;
