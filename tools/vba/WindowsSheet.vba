' Sheet module code for the "Windows" sheet.
' When a row's Unit (col H) changes, convert Width, Height, Frame Width and
' Sill Height (cols C-F) from the previous unit to the new one.
' The previous unit is kept in hidden column I ("_PrevUnit").
Option Explicit

Private Const UNIT_COL As Long = 8      ' H
Private Const PREV_COL As Long = 9      ' I (hidden)
Private Const FIRST_SIZE_COL As Long = 3 ' C
Private Const LAST_SIZE_COL As Long = 6  ' F

Private Function MmPer(ByVal u As String) As Double
    Select Case LCase$(Trim$(u))
        Case "mm": MmPer = 1#
        Case "in": MmPer = 25.4
        Case "ft": MmPer = 304.8
        Case Else: MmPer = 0#
    End Select
End Function

Private Sub Worksheet_Change(ByVal Target As Range)
    Dim hit As Range, cell As Range, c As Long
    Dim oldF As Double, newF As Double, v As Variant
    Set hit = Intersect(Target, Me.Columns(UNIT_COL))
    If hit Is Nothing Then Exit Sub
    On Error GoTo Done
    Application.EnableEvents = False
    For Each cell In hit.Cells
        If cell.Row > 1 Then
            oldF = MmPer(CStr(Me.Cells(cell.Row, PREV_COL).Value))
            newF = MmPer(CStr(cell.Value))
            If oldF > 0 And newF > 0 And oldF <> newF Then
                For c = FIRST_SIZE_COL To LAST_SIZE_COL
                    v = Me.Cells(cell.Row, c).Value
                    If Not IsEmpty(v) And IsNumeric(v) Then
                        Me.Cells(cell.Row, c).Value = Round(CDbl(v) * oldF / newF, 6)
                    End If
                Next c
            End If
            If newF > 0 Then Me.Cells(cell.Row, PREV_COL).Value = LCase$(Trim$(cell.Value))
        End If
    Next cell
Done:
    Application.EnableEvents = True
End Sub
