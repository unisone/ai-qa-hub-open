export function route(topic) {
  switch (topic) {
    case "shipping":
      return "Shipping status article";
    case "billing":
      return "Billing specialist";
    default:
      return "General support";
  }
}
