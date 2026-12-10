import { route } from "../app/route.mjs";

export default class SupportProvider {
  id() {
    return "synthetic-support-router";
  }

  async callApi(topic) {
    // The local regression control misroutes one request so a real assertion fails.
    if (process.env.QA_DEMO_BILLING_REGRESSION === "1" && topic === "billing") {
      return { output: route("other") };
    }
    return { output: route(topic) };
  }
}
