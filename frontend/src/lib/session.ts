export interface PrismUser {
  userId: string;
  name: string;
  grade: number;
}

export function getCurrentUser(): PrismUser | null {
  if (typeof window === "undefined") return null;

  const storedUser = localStorage.getItem("prism_user");

  if (!storedUser) return null;

  try {
    const user = JSON.parse(storedUser) as Partial<PrismUser>;

    if (
      typeof user.userId !== "string" ||
      typeof user.name !== "string" ||
      !user.userId.trim()
    ) {
      return null;
    }

    return {
      userId: user.userId,
      name: user.name,
      grade: typeof user.grade === "number" ? user.grade : 10,
    };
  } catch {
    return null;
  }
}

export function requireCurrentUser(): PrismUser {
  const user = getCurrentUser();

  if (!user) {
    window.location.replace("/");
    throw new Error("No active PRISM learner session.");
  }

  return user;
}
