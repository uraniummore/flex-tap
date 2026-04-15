"use client"

import { Workout } from "../types"
import { DateTime } from "luxon"
import Link from "next/link"
import { useContext, useMemo, useState } from "react"
import { BASE_URL } from "../settings"

import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"
import { Field } from "@/components/ui/field"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { ErrorContext } from "./context/ErrorProvider"

type WorkoutCardProps = {
  cardClass: string
  buttonClass: string
  workout: Workout
  handleDeleteWorkout: (workoutId: string) => void
}

const WorkoutCard = (props: WorkoutCardProps) => {
  const { cardClass, buttonClass, handleDeleteWorkout } = props
  const { addError } = useContext(ErrorContext)
  const [workout, setWorkout] = useState<Workout>(props.workout)
  const [calendarOpen, setCalendarOpen] = useState<boolean>(false)

  const initialNote = workout.note || "- - - - -"
  const noteHeight = Math.ceil(initialNote.length / 30)
  const noteMaxHeight = 5
  const noteRows = Math.min(noteHeight, noteMaxHeight)

  const selectedDate = useMemo(
    () => DateTime.fromISO(workout.date, { zone: "utc" }),
    [workout.date],
  )

  const handleDateChange = async (date: Date) => {
    if (!date) return

    const newDate = DateTime.fromJSDate(date).setZone("utc", { keepLocalTime: true })
    const isoDate = newDate.toISO()

    try {
      const response = await fetch(`${BASE_URL}/api/workouts/${workout.id}`, {
        method: "PUT",
        body: JSON.stringify({ ...workout, date: isoDate }),
      })

      if (!response.ok) {
        addError({
          title: "Failed to update workout date",
          details: await response.text().catch(() => "Response text couldn't be read."),
        })
      }

      if (isoDate) setWorkout({ ...workout, date: isoDate })
    } catch (error) {
      addError({
        title: "Failed to update workout date",
        details: error instanceof Error ? error.message : "Unknown error",
      })
    }
  }

  return (
    <div className={cardClass}>
      <Field className="mx-auto w-44">
        <Popover open={calendarOpen} onOpenChange={setCalendarOpen}>
          <PopoverTrigger asChild>
            <Button
              variant="outline"
              id="date-picker-simple"
              className="justify-start font-normal"
            >
              {selectedDate.toLocaleString(DateTime.DATE_MED)}
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-auto p-0" align="start">
            <Calendar
              mode="single"
              selected={selectedDate.toJSDate()}
              onSelect={props => {
                handleDateChange(props)
                setCalendarOpen(false)
              }}
              defaultMonth={selectedDate.toJSDate()}
              required
            />
          </PopoverContent>
        </Popover>
      </Field>
      <textarea
        className="focus:bg-bgd-dark/70 w-8/10 max-w-[250px] cursor-pointer resize-none rounded-sm text-center outline-none focus:text-white"
        rows={noteRows}
        name="note"
        value={workout.note || "- - - - -"}
        onChange={e => setWorkout({ ...workout, note: e.target.value })}
      ></textarea>
      <div className="flex w-9/10 flex-row justify-between">
        <Link className={buttonClass} href={`/workouts/${workout.id}`}>
          View
        </Link>
        <button onClick={() => handleDeleteWorkout(workout.id)} className={buttonClass}>
          Delete
        </button>
      </div>
    </div>
  )
}

export default WorkoutCard
