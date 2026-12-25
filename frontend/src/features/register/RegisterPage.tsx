import registerIllustration from "../../assets/registeR.svg";
import { AuthLayout } from "../../components/layout/AuthLayout";
import { RegisterForm } from "./components/RegisterForm";

export function RegisterPage() {
  return (
    <AuthLayout
      illustrationSrc={registerIllustration}
      illustrationAlt="Neural network architecture diagram"
      captionLeft=""
      captionRight=""
      tagline="Track accuracy by topic and build consistency."
      topLabel="Create account"
    >
      <RegisterForm />
    </AuthLayout>
  );
}

