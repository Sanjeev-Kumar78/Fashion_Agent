import { useAuth } from "../hooks/useAuth";
import OutfitGenerator from "./OutfitGenerator";

export default function OutfitGeneratorPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-linear-to-br from-black via-purple-950/20 to-black py-12 px-4">
      {user && <OutfitGenerator userId={user.id} />}
    </div>
  );
}
