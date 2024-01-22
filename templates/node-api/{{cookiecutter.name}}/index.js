const express = require("express");

const app = express();
const PORT = process.env.PORT || {{ port }};

app.use(express.json());

app.get("/healthz", (_req, res) => {
  res.json({ status: "ok" });
});

app.get("/readyz", (_req, res) => {
  res.json({ status: "ready" });
});

app.get("/", (_req, res) => {
  res.json({ service: "{{ project_name }}", version: "0.1.0" });
});

app.listen(PORT, () => {
  console.log(`{{ project_name }} listening on :${PORT}`);
});
