(define (pow n m)
  (cond
   ((= m 0) 1)
   ((even? m)
    (let ((half (pow n (/ m 2))))
      (* half half)))
   (else (* n (pow n (- m 1))))))
