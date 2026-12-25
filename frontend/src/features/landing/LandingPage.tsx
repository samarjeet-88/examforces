import { FaqSection } from "./components/FaqSection";
import { HeroSection } from "./components/HeroSection";
import { HowItWorksSection } from "./components/HowItWorksSection";
import { LandingNavbar } from "./components/LandingNavbar";
import { MoreExamsSection } from "./components/MoreExamsSection";
import { QuestionBankSection } from "./components/QuestionBankSection";
import { useAuthStatus } from "./hooks/useAuthStatus";

export function LandingPage() {
  const { isAuthenticated } = useAuthStatus();

  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <LandingNavbar isAuthenticated={isAuthenticated} />
      <main>
        <HeroSection />
        <HowItWorksSection />
        <QuestionBankSection />
        <MoreExamsSection />
        <FaqSection />
      </main>
    </div>
  );
}
