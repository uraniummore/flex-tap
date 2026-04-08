type Props = {
  onSubmit: (formData: FormData) => void
}

const ExerciseForm = ({ onSubmit }: Props) => (
  <form
    action={onSubmit}
    className="bg-bgd flex w-2/3 flex-row items-center justify-between rounded-xs px-2"
  >
    <input
      className="py-1/2 flex w-1/2 flex-row px-2 focus:outline-none"
      type="text"
      name="name"
      placeholder="Exercise Name"
      autoComplete="off"
    />
    <button type="submit">Add Exercise</button>
  </form>
)

export default ExerciseForm
