// The shape of what the server sends. Given: import these types, so that a renamed field breaks the build and not the user.
export type Approve = { type: 'approve'; id: string; to: string; amount: number };
export type Piece = { type: 'text'; text: string } | Approve;
