import { useState } from "react";
import InvoiceForm from "./InvoiceForm";
import LoginPage from "./LoginPage";

function App() {
  const [token, setToken] = useState(null);

  if (!token) {
    return <LoginPage onLogin={setToken} />;
  }
  return <InvoiceForm token={token} onLogout={() => setToken(null)} />;
}

export default App;