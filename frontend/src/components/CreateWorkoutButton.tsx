"use client"

import { useRouter } from "next/navigation"
import { BASE_URL } from "../settings"

type Props = {
  className?: string
}

export const CreateWorkoutButton = ({ className }: Props) => {
  const router = useRouter()
  const handleCreateWorkout = async () => {
    const response = await fetch(`${BASE_URL}/api/workouts`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ note: null }),
    })

    const data = await response.json()
    router.push(`${BASE_URL}/workouts/${data.id}`)
  }

  return (
    <button
      onClick={handleCreateWorkout}
      className={className}
    >
      Start a Workout
    </button>
  )
}
