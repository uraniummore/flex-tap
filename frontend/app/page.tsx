import { BASE_URL } from "@/src/settings"
import { WorkoutsList } from "@/src/components/WorkoutsList"

export const Home = async () => {
  let response: Response
  try {
    response = await fetch(`${BASE_URL}/api/workouts`)
  } catch (error) {
    throw new Error(`Failed to fetch workouts: ${String(error)}`)
  }

  if (!response.ok) {
    const body = await response.text().catch(() => "Response text couldn't be read.")
    throw new Error(
      `Failed to fetch workouts: ${response.status} ${response.statusText} ${body}`,
    )
  }

  const workouts = await response.json()

  return (
    <div className="px-4 py-2">
      <WorkoutsList initialWorkouts={workouts} />
    </div>
  )
}

export default Home
