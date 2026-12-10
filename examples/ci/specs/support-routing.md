# Support routing test plan

Open the local Support routing page with an empty form. Select the topic and
submit with Enter on **Find support**. Read the resulting status.

| Check ID | Topic | Expected status |
| --- | --- | --- |
| `shipping-form` | Shipping | Shipping status article |
| `billing-form` | Billing | Billing specialist |

The checked-in browser tests use an accessible label for the topic selector
and the status role for the result.
