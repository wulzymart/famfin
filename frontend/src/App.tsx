import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import Layout from "./components/Layout";
import Dashboard from "./components/Dashboard/Dashboard";
import TransactionList from "./components/Transactions/TransactionList";
import TransactionForm from "./components/Transactions/TransactionForm";
import ReceiptGallery from "./components/Receipts/ReceiptGallery";
import ReceiptDetail from "./components/Receipts/ReceiptDetail";
import GroceryList from "./components/Grocery/GroceryList";
import PriceTracker from "./components/Grocery/PriceTracker";
import BudgetList from "./components/Budgets/BudgetList";
import BudgetForm from "./components/Budgets/BudgetForm";
import Login from "./components/Auth/Login";
import Register from "./components/Auth/Register";

function App(): React.ReactElement {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/" element={<Layout />}>
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="transactions" element={<TransactionList />} />
              <Route path="transactions/new" element={<TransactionForm />} />
              <Route path="transactions/:id/edit" element={<TransactionForm />} />
              <Route path="receipts" element={<ReceiptGallery />} />
              <Route path="receipts/:id" element={<ReceiptDetail />} />
              <Route path="grocery" element={<GroceryList />} />
              <Route path="grocery/price-tracker" element={<PriceTracker />} />
              <Route path="budgets" element={<BudgetList />} />
              <Route path="budgets/new" element={<BudgetForm />} />
              <Route path="budgets/:id/edit" element={<BudgetForm />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
