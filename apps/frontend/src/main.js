const base = import.meta.env.VITE_API_URL || "/api";
const $ = (id) => document.getElementById(id);
let token;
let key;

const newKey = () =>
  Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");

async function call(url, body, headers = {}) {
  const response = await fetch(url, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", ...(token && { Authorization: `Bearer ${token}` }), ...headers },
    body: body && JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${response.status})`);
  return data;
}

async function refresh() {
  const me = await call("/api/me");
  $("balance").textContent = me.balance - me.reserved;
}

async function watch(jobId) {
  try {
    const job = await call(`${base}/jobs/${jobId}`);
    $("status").textContent = `Job ${jobId}: ${job.status}`;
    if (job.status === "succeeded" || job.status === "failed") return refresh();
  } catch (error) {
    $("status").textContent = `Job ${jobId}: ${error.message}`;
  }
  setTimeout(() => watch(jobId), 3000);
}

$("auth").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    token = (await call("/api/login", { email: $("email").value, password: $("password").value })).token;
    await refresh();
    $("auth").hidden = true;
    $("studio").hidden = false;
    $("status").textContent = "";
  } catch (error) {
    $("status").textContent = error.message;
  }
});

$("generate").addEventListener("click", async () => {
  $("generate").disabled = true;
  key ||= newKey();
  try {
    const { job_id } = await call(`${base}/generate`, { prompt: "demo video" }, { "Idempotency-Key": key });
    key = undefined;
    await refresh();
    watch(job_id);
  } catch (error) {
    $("status").textContent = error.message;
  }
  $("generate").disabled = false;
});
