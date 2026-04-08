import { Workout } from "@/src/types"
import { BASE_URL } from "@/src/settings"
import { DateTime } from "luxon"
import ExercisesList from "@/src/components/ExercisesList"

const Page = async ({ params }: { params: { workoutId: string } }) => {
  const { workoutId } = await params

  const response = await fetch(`${BASE_URL}/api/workouts/${workoutId}`)
  const workout: Workout = await response.json()

  const dateObject = DateTime.fromISO(workout.date)

  return (
    <div className="flex w-full flex-col items-center">
      <h1 className="text-3xl font-bold">{dateObject.toFormat("DDDD")}</h1>

      <ExercisesList workout={workout} />
    </div>
  )
}

export default Page
