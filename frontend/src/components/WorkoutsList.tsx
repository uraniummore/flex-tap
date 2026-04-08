"use client"

import { Workout } from "../types"
import { useContext, useState } from "react"
import { BASE_URL } from "../settings"
import { ErrorContext } from "./context/ErrorProvider"
import { ANIMATED_BUTTON_CLASS } from "../sharedClasses"
import { CreateWorkoutButton } from "./CreateWorkoutButton"
import WorkoutCard from "./WorkoutCard"

export const WorkoutsList = ({ initialWorkouts }: { initialWorkouts: Workout[] }) => {
  const [workouts, setWorkouts] = useState(initialWorkouts)

  const { addError } = useContext(ErrorContext)
  const buttonClass = `${ANIMATED_BUTTON_CLASS} rounded-sm px-2 py-1 hover:bg-transparent`

  const handleDeleteWorkout = async (workoutId: string) => {
    const response = await fetch(`${BASE_URL}/api/workouts/${workoutId}`, {
      method: "DELETE",
    })

    if (!response.ok) {
      addError({
        title: "Failed to delete workout",
        details: await response.text().catch(() => "Response text couldn't be read."),
      })

      return
    }

    setWorkouts(oldWorkouts =>
      oldWorkouts.filter((workout: Workout) => workout.id !== workoutId),
    )

    const freshWorkoutsResponse = await fetch(`${BASE_URL}/api/workouts`)

    if (!freshWorkoutsResponse.ok) {
      addError({
        title: "Failed to fetch updated workouts",
        details: await freshWorkoutsResponse
          .text()
          .catch(() => "Response text couldn't be read."),
      })

      return
    }

    const freshWorkoutsData = await freshWorkoutsResponse.json()
    setWorkouts(() => freshWorkoutsData)
  }

  const cardStyle =
    "bg-bgd text-font flex w-full max-w-[300px] flex-col items-center justify-between rounded-md py-4"

  return (
    <div className="flex w-full flex-col items-center">
      <h1 className="mt-6 mb-2 w-fit text-2xl font-bold">Workouts</h1>
      <div className="flex w-full max-w-[400px] flex-col items-center gap-2">
        <CreateWorkoutButton
          className={`${cardStyle} hover:bg-bgd-dark hover:text-white`}
        />
        {workouts?.map((workout: Workout) => (
          <WorkoutCard
            key={workout.id}
            cardClass={cardStyle}
            buttonClass={buttonClass}
            workout={workout}
            handleDeleteWorkout={handleDeleteWorkout}
          />
        ))}
      </div>
    </div>
  )
}
