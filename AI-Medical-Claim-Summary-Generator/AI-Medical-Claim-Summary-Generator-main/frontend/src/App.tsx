import { BrowserRouter, Route, Routes } from "react-router-dom";
import { TopNav } from "@/components/TopNav";
import { HomePage } from "@/pages/HomePage";
import { ClaimsListPage } from "@/pages/ClaimsListPage";
import { ClaimDetailPage } from "@/pages/ClaimDetailPage";

export function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-paper">
        <TopNav />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/claims" element={<ClaimsListPage />} />
          <Route path="/claims/:claimId" element={<ClaimDetailPage />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
