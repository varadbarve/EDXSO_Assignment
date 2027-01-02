import http from "k6/http";
import { Counter, Trend } from "k6/metrics";

const tokens = __ENV.TOKENS.split(",");
const accepted = new Counter("jobs_accepted");
const limited = new Counter("jobs_rate_limited");
const errors = new Counter("jobs_other_errors");
const latency = new Trend("generate_ms", true);

export const options = {
  scenarios: { burst: { executor: "per-vu-iterations", vus: 50, iterations: 1 } },
};

export default function () {
  const response = http.post(`${__ENV.BASE_URL}/api/generate`, JSON.stringify({ prompt: "load test" }), {
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${tokens[__VU - 1]}`,
      "Idempotency-Key": `load-${__ENV.RUN}-${__VU}`,
    },
  });
  latency.add(response.timings.duration);
  if (response.status === 202) accepted.add(1);
  else if (response.status === 429) limited.add(1);
  else errors.add(1);
}
