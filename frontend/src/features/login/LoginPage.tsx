import loginIllustration from "../../assets/login.svg";
import { AuthLayout } from "../../components/layout/AuthLayout";
import { LoginForm } from "./components/LoginForm";

export function LoginPage() {
  return (
    <AuthLayout
      illustrationSrc={loginIllustration}
      illustrationAlt="Data clustering visualization with decision boundaries"
      captionLeft=""
      captionRight=""
      tagline="Focused daily practice and streak tracking."
      topLabel="Sign in"
    >
      <LoginForm />
    </AuthLayout>
  );
}

