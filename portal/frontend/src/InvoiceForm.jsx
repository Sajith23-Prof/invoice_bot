import { useState } from "react";

const FIELDS = [
  { name: "supplier", label: "Supplier", type: "text" },
  { name: "trn", label: "TRN", type: "text" },
  { name: "invoice_no", label: "Invoice number", type: "text" },
  { name: "po_number", label: "PO number", type: "text" },
  { name: "invoice_date", label: "Invoice date", type: "date" },
  { name: "amount", label: "Amount (AED)", type: "number" },
  { name: "vat", label: "VAT (AED)", type: "number" },
  { name: "total", label: "Total (AED)", type: "number" },
];

function InvoiceForm({ token, onLogout }) {
  const [message, setMessage] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");
    const form = event.currentTarget;
    const invoice = Object.fromEntries(new FormData(form));

    const response = await fetch("/api/invoices", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(invoice),
    });

    if (response.status === 201) {
      setMessage(`Invoice ${invoice.invoice_no} saved`);
      form.reset();
    } else if (response.status === 409) {
      setMessage("Invoice already exists");
    } else if (response.status === 401) {
      setMessage("Please log in again");
    } else {
      setMessage("Could not save the invoice");
    }
  }

  return (
    <main className="card">
      <h1>Add Invoice</h1>
      <form onSubmit={handleSubmit}>
        {FIELDS.map((field) => (
          <div className="field" key={field.name}>
            <label htmlFor={field.name}>{field.label}</label>
            <input
              id={field.name}
              name={field.name}
              type={field.type}
              step={field.type === "number" ? "0.01" : undefined}
              required
            />
          </div>
        ))}
        <button type="submit">Save invoice</button>
      </form>
      <p role="status">{message}</p>
      <button onClick={onLogout}>Logout</button>
    </main>
  );
}

export default InvoiceForm;