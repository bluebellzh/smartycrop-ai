"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function StylesPage() {
  const router = useRouter();

  useEffect(() => {
    // Redirect to templates page
    router.replace('/templates');
  }, [router]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
      <div className="text-center">
        <p className="text-gray-600">Redirecting to templates...</p>
      </div>
    </div>
  );
}