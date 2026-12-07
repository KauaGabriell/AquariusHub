import { Outlet } from "react-router-dom"
import { SiteFooter } from "../components/SiteFooter"
import { SiteHeader } from "../components/SiteHeader"

export function AppLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-page text-ink">
      <SiteHeader />
      <main className="mx-auto w-[min(100%-40px,1120px)] flex-1 py-10 sm:py-16">
        <Outlet />
      </main>
      <SiteFooter />
    </div>
  )
}
